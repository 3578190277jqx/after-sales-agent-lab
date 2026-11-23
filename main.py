import sys
from typing import  Any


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


def main() -> None:
    if len(sys.argv) < 2:
        print("用法: python main.py <订单号>")
        print("示例: python main.py ORD-1001")
        sys.exit(1)

    order_id = sys.argv[1]
    order = lookup_order(order_id)

    if order:
        print(f"查询成功 -> 订单号: {order['order_id']} | 商品: {order['item']} | 状态: {order['status']} | 金额: ¥{order['amount']:.2f}")
    else:
        print(f"未找到订单: {order_id}")


if __name__ == "__main__":
    main()