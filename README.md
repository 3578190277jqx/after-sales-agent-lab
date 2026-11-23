# 售后 Agent 练习

参考 [HelpPilot](https://github.com/poysa213/HelpPilot) 的售后审批场景，从本地订单查询开始，逐步接入工具调用和 LangGraph 人工审批。订单数据用于模拟练习。

## 运行

在 Windows PowerShell 中，从项目目录传入一个订单号：

```powershell
.\.venv\Scripts\python.exe .\main.py ORD-1001
```

查到时显示订单号、商品、状态和金额。查不到时显示提示。输入的订单号允许小写和首尾空格。

## 第一步：查订单

`main.py` 内置三条虚构订单。`lookup_order(order_id)` 查到时返回记录，查不到时返回 `None`。这一阶段只使用 Python 标准库。

可以分别用下列命令检查存在和不存在的订单：

```powershell
.\.venv\Scripts\python.exe .\main.py ORD-1001
.\.venv\Scripts\python.exe .\main.py ORD-9999
```

第一条应显示金额为 599.00 元的 `ORD-1001`，第二条应输出未找到提示。

## 第二步：模拟工具调用

运行 `--demo` 查看正常查单、未知工具和缺少订单号三种情况：

```powershell
.\.venv\Scripts\python.exe .\main.py --demo
```

`dispatch_tool_call()` 接收包含 `name` 和 `arguments` 的字典。它先检查工具名和参数，再调用 `lookup_order()`。演示使用本地构造的请求。
