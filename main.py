
import sys
from typing import Any

ORDERS: dict[str, dict[str, Any]] = {
    "ORD-1001": {
        "order_id": "ORD-1001",
        "item": "无线降噪耳机",
        "status": "已签收",
        "amount": 599.00,
    },
    "ORD-1002": {
        "order_id": "ORD-1002",
        "item": "机械键盘",
        "status": "运输中",
        "amount": 349.00,
    },
    "ORD-1003": {
        "order_id": "ORD-1003",
        "item": "人体工学椅",
        "status": "已退款",
        "amount": 1299.00,
    },
}


def lookup_order(order_id: str) -> dict[str, Any] | None:

    return ORDERS.get(order_id.strip().upper())


def dispatch_tool_call(tool_call: dict[str, Any]) -> dict[str, Any]:

    tool_name = tool_call.get("name")
    args = tool_call.get("arguments")


    if tool_name != "lookup_order":
        return {
            "ok": False,
            "error": f"不支持的工具名: {tool_name!r}，仅支持 'lookup_order'",
        }

    if not isinstance(args, dict):
        return {
            "ok": False,
            "error": "参数格式错误: 'arguments' 必须为字典",
        }

    order_id = args.get("order_id")
    if not isinstance(order_id, str) or not order_id.strip():
        return {
            "ok": False,
            "error": "缺少必填参数或参数为空: 'order_id'",
        }


    order = lookup_order(order_id)
    if order is None:
        return {
            "ok": False,
            "error": f"未找到订单: {order_id}",
        }

    return {
        "ok": True,
        "data": order,
    }

def run_demo() -> None:
    test_cases = [
        (
            "场景 1：正常查单",
            {"name": "lookup_order", "arguments": {"order_id": "ORD-1001"}},
        ),
        (
            "场景 2：工具名不支持",
            {"name": "delete_order", "arguments": {"order_id": "ORD-1001"}},
        ),
        (
            "场景 3：缺少订单号",
            {"name": "lookup_order", "arguments": {}},
        ),
    ]

    for label, mock_request in test_cases:
        print(f"=== {label} ===")
        print(f"请求载荷: {mock_request}")
        result = dispatch_tool_call(mock_request)
        print(f"执行结果: {result}\n")


def main() -> None:
    if len(sys.argv) < 2:
        print("用法:")
        print("  python main.py <订单号>   # 直接查询本地订单（例如: python main.py ORD-1002）")
        print("  python main.py --demo     # 运行模拟工具调用分发演示")
        sys.exit(1)

    arg = sys.argv[1]

    if arg == "--demo":
        run_demo()
        return

    order = lookup_order(arg)
    if order:
        print(
            f"查询成功 -> 订单号: {order['order_id']} | "
            f"商品: {order['item']} | 状态: {order['status']} | 金额: ¥{order['amount']:.2f}"
        )
    else:
        print(f"未找到订单: {arg}")


if __name__ == "__main__":
    main()
