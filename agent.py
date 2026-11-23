import json
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

from main import dispatch_tool_call

# 加载项目根目录 .env 文件中的环境变量
load_dotenv()

# 提供给 DeepSeek 的工具声明（JSON Schema）
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "根据订单号查询本地订单的状态、商品名称和金额信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "订单编号，例如 ORD-1001 或 ORD-1002",
                    }
                },
                "required": ["order_id"],
            },
        },
    }
]


def get_user_query() -> str:
    """从命令行读取用户查询问题。"""
    if len(sys.argv) < 2 or not " ".join(sys.argv[1:]).strip():
        print("用法: python agent.py <你的问题>")
        print('示例: python agent.py "帮我查一下 ORD-1002"')
        sys.exit(1)
    return " ".join(sys.argv[1:]).strip()


def main() -> None:
    user_query = get_user_query()

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("未检测到 DEEPSEEK_API_KEY，请检查项目目录下的 .env 文件。")

    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")

    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
    )

    messages: list[dict] = [
        {
            "role": "system",
            "content": (
                "你是一个电商售后客服助手。查询订单时必须调用 lookup_order 工具，"
                "不要编造订单信息。如果用户没有提供订单号，请礼貌提示用户提供订单号。"
            ),
        },
        {"role": "user", "content": user_query},
    ]

    # 第 1 次请求：携带 tools 定义，让模型决定是否调用工具
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
    )

    assistant_msg = response.choices[0].message

    # 情况 A：模型未触发工具调用（例如用户未提供订单号，模型直接追问）
    if not assistant_msg.tool_calls:
        print(f"[最终客服回复]\n{assistant_msg.content}")
        return

    # 情况 B：模型同时请求了多个工具调用（第 3 项要求：第一版限制一次查一单）
    if len(assistant_msg.tool_calls) > 1:
        print(f"[提示] 检测到同时查询 {len(assistant_msg.tool_calls)} 笔订单，当前版本仅支持一次查询一单，请拆开提问。")
        return

    tool_call = assistant_msg.tool_calls[0]
    tool_name = tool_call.function.name
    raw_args = tool_call.function.arguments

    print(f"[模型请求调用工具] 工具名: {tool_name} | 原始参数: {raw_args}")

    # 情况 C：解析模型返回的参数 JSON（第 2 项要求：捕获 JSONDecodeError）
    try:
        parsed_args = json.loads(raw_args)
    except json.JSONDecodeError:
        print(f"[错误] 模型返回的参数不是合法的 JSON 格式，已终止本次查询: {raw_args!r}")
        return

    # 交给 main.py 中的 dispatch_tool_call() 进行校验并执行查询
    tool_result = dispatch_tool_call(
        {
            "name": tool_name,
            "arguments": parsed_args,
        }
    )
    print(f"[本地工具执行结果] {tool_result}")

    if not tool_result.get("ok"):
        print(f"\n[最终客服回复]\n{tool_result.get('error', '查询失败，请核对订单号后重试。')}")
        return



    # 将模型的 tool_calls 消息与本地执行结果追加到上下文，发起第 2 次请求生成最终回复
    messages.append(assistant_msg)
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(tool_result, ensure_ascii=False),
        }
    )

    final_response = client.chat.completions.create(
        model=model,
        messages=messages,
    )
    print(f"\n[最终客服回复]\n{final_response.choices[0].message.content}")


if __name__ == "__main__":
    main()