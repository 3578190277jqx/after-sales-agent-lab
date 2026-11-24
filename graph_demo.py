import sys
from typing import Any, TypedDict
from langgraph.graph import END, START, StateGraph

from main import dispatch_tool_call


# 1. 定义状态：初始仅需传入 order_id，后续节点逐步填充 result 与 answer
class OrderState(TypedDict, total=False):
    order_id: str
    result: dict[str, Any]
    answer: str


# 2. 查单节点：复用第二步的 dispatch_tool_call()
def lookup_node(state: OrderState) -> dict[str, Any]:
    order_id = state.get("order_id", "")
    tool_call = {
        "name": "lookup_order",
        "arguments": {"order_id": order_id},
    }
    tool_result = dispatch_tool_call(tool_call)
    return {"result": tool_result}


# 3. 路径分支处理节点：分别生成成功与失败的 answer
def format_success_node(state: OrderState) -> dict[str, Any]:
    order = state["result"]["data"]
    answer = (
        f"订单 {order['order_id']} 查询成功：商品为【{order['item']}】，"
        f"当前状态为「{order['status']}」，实付金额 ¥{order['amount']:.2f}。"
    )
    return {"answer": answer}


def format_error_node(state: OrderState) -> dict[str, Any]:
    error_msg = state["result"].get("error", "未知查询错误")
    return {"answer": f"查询未通过：{error_msg}"}


# 4. 条件路由函数：根据 result["ok"] 决定流向哪个节点
def route_by_lookup_result(state: OrderState) -> str:
    if state.get("result", {}).get("ok"):
        return "format_success"
    return "format_error"


# 5. 构建并编译 StateGraph
def build_order_graph():
    builder = StateGraph(OrderState)

    builder.add_node("lookup", lookup_node)
    builder.add_node("format_success", format_success_node)
    builder.add_node("format_error", format_error_node)

    builder.add_edge(START, "lookup")
    builder.add_conditional_edges(
        "lookup",
        route_by_lookup_result,
        {
            "format_success": "format_success",
            "format_error": "format_error",
        },
    )
    builder.add_edge("format_success", END)
    builder.add_edge("format_error", END)

    return builder.compile()


def main() -> None:
    app = build_order_graph()

    # 若命令行指定了订单号则按指定单号运行，否则默认演示正常单号与异常单号两条分支
    test_ids = [sys.argv[1]] if len(sys.argv) > 1 else ["ORD-1002", "ORD-9999"]

    for oid in test_ids:
        final_state = app.invoke({"order_id": oid})
        print(f"输入订单号: {oid}")
        print(f"最终状态 answer: {final_state['answer']}\n")


if __name__ == "__main__":
    main()