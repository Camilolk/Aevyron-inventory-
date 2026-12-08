"""Aevyron Inventory - minimal inventory API (in-memory MVP)."""
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Aevyron Inventory API", version="0.1.0")

class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    min_stock: int = Field(default=5, ge=0)

class MovementCreate(BaseModel):
    quantity: int = Field(gt=0)
    kind: str

products: dict[int, dict] = {}
movements: list[dict] = []
next_id = 1

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/products")
def list_products():
    return list(products.values())

@app.post("/products", status_code=201)
def create_product(payload: ProductCreate):
    global next_id
    if any(p["sku"] == payload.sku for p in products.values()):
        raise HTTPException(status_code=409, detail="SKU already exists")
    product = {"id": next_id, **payload.model_dump()}
    products[next_id] = product
    next_id += 1
    return product

@app.post("/products/{product_id}/movements", status_code=201)
def move_stock(product_id: int, payload: MovementCreate):
    product = products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if payload.kind not in ("in", "out"):
        raise HTTPException(status_code=422, detail="kind must be 'in' or 'out'")
    if payload.kind == "out" and payload.quantity > product["stock"]:
        raise HTTPException(status_code=409, detail="Insufficient stock")
    change = payload.quantity if payload.kind == "in" else -payload.quantity
    product["stock"] += change
    movement = {"id": len(movements) + 1, "product_id": product_id, "kind": payload.kind, "quantity": payload.quantity, "stock_after": product["stock"]}
    movements.append(movement)
    return movement

@app.get("/products/{product_id}/movements")
def product_movements(product_id: int):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    return [movement for movement in movements if movement["product_id"] == product_id]

@app.get("/dashboard")
def dashboard():
    return {
        "products": len(products),
        "total_units": sum(p["stock"] for p in products.values()),
        "low_stock": [p for p in products.values() if p["stock"] <= p["min_stock"]],
    }
