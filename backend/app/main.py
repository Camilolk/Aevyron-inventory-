"""Persistent inventory API."""
import os
import sqlite3
from contextlib import contextmanager
from decimal import Decimal
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Aevyron Inventory API", version="0.2.0")
DB_PATH = os.getenv("AEVYRON_DB", "inventory.sqlite3")

@contextmanager
def database():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY, sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL, price TEXT NOT NULL,
            stock INTEGER NOT NULL CHECK(stock>=0),
            min_stock INTEGER NOT NULL CHECK(min_stock>=0)
        );
        CREATE TABLE IF NOT EXISTS movements (
            id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id),
            kind TEXT NOT NULL CHECK(kind IN ('in','out')),
            quantity INTEGER NOT NULL CHECK(quantity>0),
            stock_after INTEGER NOT NULL CHECK(stock_after>=0),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.execute("BEGIN IMMEDIATE")
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0, decimal_places=2, max_digits=14)
    stock: int = Field(default=0, ge=0, le=1000000000)
    min_stock: int = Field(default=5, ge=0, le=1000000000)

class MovementCreate(BaseModel):
    quantity: int = Field(gt=0, le=1000000000)
    kind: Literal["in", "out"]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/products")
def list_products():
    with database() as db:
        return [dict(r) for r in db.execute("SELECT * FROM products ORDER BY id")]

@app.post("/products", status_code=201)
def create_product(payload: ProductCreate):
    with database() as db:
        try:
            cur = db.execute("INSERT INTO products(sku,name,price,stock,min_stock) VALUES(?,?,?,?,?)",
                (payload.sku, payload.name, str(payload.price), payload.stock, payload.min_stock))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, "SKU already exists") from exc
        pid = cur.lastrowid
        if payload.stock:
            db.execute("INSERT INTO movements(product_id,kind,quantity,stock_after) VALUES(?,?,?,?)",
                (pid, "in", payload.stock, payload.stock))
        return dict(db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone())

@app.post("/products/{product_id}/movements", status_code=201)
def move_stock(product_id: int, payload: MovementCreate):
    with database() as db:
        product = db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
        if product is None:
            raise HTTPException(404, "Product not found")
        stock = product["stock"] + (payload.quantity if payload.kind == "in" else -payload.quantity)
        if stock < 0:
            raise HTTPException(409, "Insufficient stock")
        if stock > 1000000000:
            raise HTTPException(409, "Stock limit exceeded")
        db.execute("UPDATE products SET stock=? WHERE id=?", (stock, product_id))
        cur = db.execute("INSERT INTO movements(product_id,kind,quantity,stock_after) VALUES(?,?,?,?)",
            (product_id, payload.kind, payload.quantity, stock))
        return dict(db.execute("SELECT * FROM movements WHERE id=?", (cur.lastrowid,)).fetchone())

@app.get("/products/{product_id}/movements")
def product_movements(product_id: int):
    with database() as db:
        if not db.execute("SELECT id FROM products WHERE id=?", (product_id,)).fetchone():
            raise HTTPException(404, "Product not found")
        return [dict(r) for r in db.execute("SELECT * FROM movements WHERE product_id=? ORDER BY id", (product_id,))]

@app.get("/dashboard")
def dashboard():
    with database() as db:
        rows = [dict(r) for r in db.execute("SELECT * FROM products")]
        return {"products": len(rows), "total_units": sum(p["stock"] for p in rows),
                "low_stock": [p for p in rows if p["stock"] <= p["min_stock"]]}
