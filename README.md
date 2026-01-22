# E-commerce Engineering - 漏洞复现项目

本项目是了一个电子商务系统中的订单模块。

## 📋 项目概述

### 技术栈

- **FastAPI**: Web 框架
- **SQLAlchemy**: ORM
- **SQLite**: 数据库
- **Pydantic**: 数据验证
- **Pytest**: 测试框架
- **httpx**: HTTP 客户端

## 🚀 快速开始

### 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd ecommerce-engineering

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 运行测试（漏洞复现）

```bash
# 运行所有测试
pytest tests/test_flow.py -v -s
```

### 启动服务

```bash
uvicorn app.main:app --reload
```

访问 http://localhost:8000/docs 查看 API 文档。

## 🔍 漏洞分析

### 测试用例说明

#### 测试 1: 正常订单（test_normal_order）
```python
response = client.post("/orders", json={"product_id": 1, "quantity": 10})
assert response.status_code == 200
assert data["total_amount"] == 10000.0  # 10 * 1000
```

#### 测试 2: 负金额（test_negative_quantity_exploit）
```python
response = client.post("/orders", json={"product_id": 1, "quantity": -50})
assert response.status_code == 200  # 漏洞存在！系统接受了负数
assert data["total_amount"] < 0  # 金额为负
assert product.stock == 150  # 库存从 100 增加到 150（+50）
```

## 📁 项目结构

```
ecommerce-engineering/
├── app/
│   ├── main.py          # FastAPI 应用入口
│   ├── database.py      # 数据库连接配置
│   ├── models.py        # SQLAlchemy 模型（Product, Order）
│   ├── schemas.py       # Pydantic 数据模型
│   └── services.py      # 业务逻辑（漏洞存在于此）
├── tests/
│   └── test_flow.py     # 测试用例（漏洞复现）
├── requirements.txt     # 项目依赖
└── README.md            # 项目文档
```

## 🎯 核心文件说明

### app/models.py
定义数据库模型：
- `Product`: 商品表（id, name, price, stock）
- `Order`: 订单表（id, product_id, quantity, total_amount, created_at）

### app/services.py
业务逻辑：
- `process_create_order`: 创建订单（未验证 quantity 为正）

### tests/test_flow.py
复现测试：
- `test_normal_order`: 验证正常订单流程
- `test_negative_quantity_exploit`: 验证负金额漏洞

## 🔒 安全建议

1. **输入验证**：所有用户输入都必须进行严格验证（尤其是数量、金额等关键字段）
2. **业务逻辑检查**：在核心业务逻辑中添加约束（如数量 > 0、库存足够等）
3. **单元测试**：为每个业务逻辑编写测试用例，覆盖正常和异常场景
4. **代码审查**：定期审查核心业务逻辑代码
5. **监控告警**：对异常订单（如负金额）设置监控和告警

