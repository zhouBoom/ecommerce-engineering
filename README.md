# E-commerce Engineering - 漏洞复现项目

本项目是了一个电子商务系统中的**负金额订单漏洞**（Negative Quantity Exploit），这是一个典型的业务逻辑漏洞。

## 📋 项目概述

### 漏洞描述

系统允许用户提交负数的购买数量（如 -50），导致：
1. **订单金额为负数**（系统倒找钱给用户）
2. **库存错误增加**（购买 -50 个商品，库存反而增加 50）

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

#### 预期输出

```
tests/test_flow.py::test_normal_order PASSED
tests/test_flow.py::test_negative_quantity_exploit 
[!] 漏洞复现成功！系统生成了一个负金额订单: -50000.0
PASSED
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

#### 测试 2: 负金额漏洞（test_negative_quantity_exploit）
```python
response = client.post("/orders", json={"product_id": 1, "quantity": -50})
assert response.status_code == 200  # 漏洞存在！系统接受了负数
assert data["total_amount"] < 0  # 金额为负
assert product.stock == 150  # 库存从 100 增加到 150（+50）
```

### 漏洞原理

系统在创建订单时未对 `quantity` 参数进行**非负数验证**，导致：

```python
# 伪代码示例（漏洞存在）
def create_order(db, product_id, quantity):
    product = db.query(Product).get(product_id)
    product.stock -= quantity  # 当 quantity 为负时，库存增加！
    total_amount = product.price * quantity  # 当 quantity 为负时，金额为负！
    # ... 保存订单
```

## 🛡️ 修复建议

### 方法 1: 在 Pydantic 模型中验证

```python
from pydantic import BaseModel, Field

class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0, description="购买数量必须大于 0")
```

### 方法 2: 在业务逻辑中验证

```python
def process_create_order(db, order):
    if order.quantity <= 0:
        raise HTTPException(status_code=400, detail="购买数量必须大于 0")
    # ... 后续逻辑
```

### 方法 3: 数据库层面约束

```python
from sqlalchemy import CheckConstraint

class Order(Base):
    __tablename__ = "orders"
    # ...
    quantity = Column(Integer, CheckConstraint('quantity > 0'), nullable=False)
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
包含漏洞的业务逻辑：
- `process_create_order`: 创建订单（未验证 quantity 为正）

### tests/test_flow.py
漏洞复现测试：
- `test_normal_order`: 验证正常订单流程
- `test_negative_quantity_exploit`: 验证负金额漏洞

## 📊 测试结果

### 漏洞存在时

```bash
pytest tests/test_flow.py -v -s
```

```
collected 2 items                                                                                                              

tests/test_flow.py::test_normal_order PASSED
tests/test_flow.py::test_negative_quantity_exploit 
[!] 漏洞复现成功！系统生成了一个负金额订单: -50000.0
PASSED
```

### 漏洞修复后

修复后，`test_negative_quantity_exploit` 测试应该**失败**（因为系统拒绝了负数订单）：

```bash
pytest tests/test_flow.py::test_negative_quantity_exploit -v -s
```

```
FAILED tests/test_flow.py::test_negative_quantity_exploit - AssertionError: 漏洞演示失败：服务器居然拦截了负数？
```

此时需要更新测试用例的断言，预期返回 400 错误：

```python
def test_negative_quantity_exploit(setup_db):
    response = client.post("/orders", json={"product_id": 1, "quantity": -50})
    assert response.status_code == 400  # 漏洞已修复！
```

## 🔒 安全建议

1. **输入验证**：所有用户输入都必须进行严格验证（尤其是数量、金额等关键字段）
2. **业务逻辑检查**：在核心业务逻辑中添加约束（如数量 > 0、库存足够等）
3. **单元测试**：为每个业务逻辑编写测试用例，覆盖正常和异常场景
4. **代码审查**：定期审查核心业务逻辑代码
5. **监控告警**：对异常订单（如负金额）设置监控和告警

## 📝 总结

本项目通过一个简单的电子商务系统，演示了**业务逻辑漏洞**的危害和检测方法。负金额订单漏洞虽然简单，但在实际系统中可能导致严重的财务损失。

**关键教训**：
- 永远不要信任用户输入
- 业务逻辑验证和数据验证同样重要
- 自动化测试是发现漏洞的有效手段

---

**注意**：本项目仅用于教育目的，展示如何发现和修复安全漏洞。在生产环境中，应实施更严格的安全措施。
