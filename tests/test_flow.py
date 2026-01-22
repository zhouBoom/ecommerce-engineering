import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from fastapi import FastAPI

class TestClient:
    def __init__(self, app: FastAPI, base_url: str = "http://testserver"):
        self.app = app
        self.base_url = base_url
        self._client = AsyncClient(base_url=base_url, transport=ASGITransport(app=app))
    
    def post(self, path: str, **kwargs):
        return asyncio.run(self._client.post(path, **kwargs))
    
    def get(self, path: str, **kwargs):
        return asyncio.run(self._client.get(path, **kwargs))
    
    def __enter__(self):
        self._client.__enter__()
        return self
    
    def __exit__(self, *args):
        return self._client.__exit__(*args)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import Product

# === 测试环境配置 ===
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app=app, base_url="http://testserver")

@pytest.fixture(scope="module")
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    # 初始化一个库存为 100 的手机
    product = Product(name="Test Phone", price=1000.0, stock=100)
    db.add(product)
    db.commit()
    yield
    Base.metadata.drop_all(bind=engine)

# === 测试用例 ===

def test_normal_order(setup_db):
    """测试 1: 正常购买 10 个"""
    response = client.post("/orders", json={"product_id": 1, "quantity": 10})
    assert response.status_code == 200
    data = response.json()
    assert data["total_amount"] == 10000.0
    # 此时库存应剩 90

def test_negative_quantity_exploit(setup_db):
    """测试 2: 恶意攻击，购买 -50 个 (逻辑漏洞演示)"""
    response = client.post("/orders", json={"product_id": 1, "quantity": -50})
    
    assert response.status_code == 200, "漏洞演示失败：服务器居然拦截了负数？"
    
    data = response.json()
    assert data["quantity"] == -50
    assert data["total_amount"] < 0
    
    # 验证数据库库存
    db = TestingSessionLocal()
    product = db.query(Product).filter(Product.id == 1).first()
    
    # 原因：test_normal_order 已经买走了 10 个，剩 90。
    # 90 - (-50) = 140
    assert product.stock == 140, f"库存应该是 140，但实际是 {product.stock}"
    
    db.close()
