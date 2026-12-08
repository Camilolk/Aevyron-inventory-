"""Persistent inventory API."""
import os
import sqlite3
from contextlib import contextmanager
from decimal import Decimal
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import Response
import csv
import io
from .security import hash_password, verify_password, new_session, session_digest, permitted
import time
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
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY, password_hash TEXT NOT NULL, role TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            digest TEXT PRIMARY KEY, username TEXT NOT NULL REFERENCES users(username), expires INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, contact TEXT NOT NULL DEFAULT ''
        );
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
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(products)")}
        if "category_id" not in columns:
            conn.execute("ALTER TABLE products ADD COLUMN category_id INTEGER REFERENCES categories(id)")
        if "supplier_id" not in columns:
            conn.execute("ALTER TABLE products ADD COLUMN supplier_id INTEGER REFERENCES suppliers(id)")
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

class Login(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)

class UserCreate(Login):
    role: Literal["admin", "supervisor", "warehouse"]

def require(permission):
    def check(authorization: str = Header(default="")):
        if not authorization.startswith("Bearer "):
            raise HTTPException(401, "Authentication required")
        with database() as db:
            user = db.execute("SELECT u.username,u.role FROM sessions s JOIN users u ON s.username=u.username WHERE s.digest=? AND s.expires>?", (session_digest(authorization[7:]), int(time.time()))).fetchone()
            if not user:
                raise HTTPException(401, "Invalid or expired session")
            if not permitted(user["role"], permission):
                raise HTTPException(403, "Permission denied")
            return dict(user)
    return check

@app.post("/auth/login")
def login(payload: Login):
    with database() as db:
        user = db.execute("SELECT * FROM users WHERE username=?", (payload.username,)).fetchone()
        if not user or not verify_password(payload.password, user["password_hash"]):
            raise HTTPException(401, "Invalid credentials")
        token, digest = new_session()
        db.execute("DELETE FROM sessions WHERE expires<=?", (int(time.time()),))
        db.execute("INSERT INTO sessions VALUES(?,?,?)", (digest, user["username"], int(time.time())+3600))
        return {"token": token, "role": user["role"]}

@app.post("/auth/logout")
def logout(authorization: str = Header(default="")):
    if authorization.startswith("Bearer "):
        with database() as db:
            db.execute("DELETE FROM sessions WHERE digest=?", (session_digest(authorization[7:]),))
    return {"status": "ok"}

@app.post("/users", status_code=201, dependencies=[Depends(require("users"))])
def create_user(payload: UserCreate):
    try:
        encoded = hash_password(payload.password)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    with database() as db:
        try:
            db.execute("INSERT INTO users VALUES(?,?,?)", (payload.username, encoded, payload.role))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, "Username already exists") from exc
    return {"username": payload.username, "role": payload.role}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/products", dependencies=[Depends(require("read"))])
def list_products():
    with database() as db:
        return [dict(r) for r in db.execute("SELECT * FROM products ORDER BY id")]

@app.post("/products", status_code=201, dependencies=[Depends(require("create"))])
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

@app.post("/products/{product_id}/movements", status_code=201, dependencies=[Depends(require("move"))])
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

@app.get("/products/{product_id}/movements", dependencies=[Depends(require("read"))])
def product_movements(product_id: int):
    with database() as db:
        if not db.execute("SELECT id FROM products WHERE id=?", (product_id,)).fetchone():
            raise HTTPException(404, "Product not found")
        return [dict(r) for r in db.execute("SELECT * FROM movements WHERE product_id=? ORDER BY id", (product_id,))]

@app.get("/dashboard", dependencies=[Depends(require("read"))])
def dashboard():
    with database() as db:
        rows = [dict(r) for r in db.execute("SELECT * FROM products")]
        return {"products": len(rows), "total_units": sum(p["stock"] for p in rows),
                "low_stock": [p for p in rows if p["stock"] <= p["min_stock"]]}

@app.get("/users", dependencies=[Depends(require("users"))])
def list_users():
    with database() as db:
        return [dict(row) for row in db.execute("SELECT username,role FROM users ORDER BY username")]

@app.get("/reports/inventory.csv", dependencies=[Depends(require("report"))])
def inventory_report():
    def safe(value):
        return "'" + value if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")) else value
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["SKU", "Name", "Price", "Stock", "Minimum stock"])
    with database() as db:
        for row in db.execute("SELECT sku,name,price,stock,min_stock FROM products ORDER BY sku"):
            writer.writerow([safe(value) for value in row])
    return Response(content="\ufeff"+output.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=inventory.csv"})

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)

class SupplierCreate(CategoryCreate):
    contact: str = Field(default="", max_length=200)

class ProductClassification(BaseModel):
    category_id: int | None = None
    supplier_id: int | None = None

@app.get("/categories", dependencies=[Depends(require("read"))])
def categories():
    with database() as db:
        return [dict(row) for row in db.execute("SELECT * FROM categories ORDER BY name")]

@app.post("/categories", status_code=201, dependencies=[Depends(require("create"))])
def add_category(payload: CategoryCreate):
    with database() as db:
        try:
            cur = db.execute("INSERT INTO categories(name) VALUES(?)", (payload.name,))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, "Category already exists") from exc
        return {"id": cur.lastrowid, "name": payload.name}

@app.get("/suppliers", dependencies=[Depends(require("read"))])
def suppliers():
    with database() as db:
        return [dict(row) for row in db.execute("SELECT * FROM suppliers ORDER BY name")]

@app.post("/suppliers", status_code=201, dependencies=[Depends(require("create"))])
def add_supplier(payload: SupplierCreate):
    with database() as db:
        try:
            cur = db.execute("INSERT INTO suppliers(name,contact) VALUES(?,?)", (payload.name,payload.contact))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, "Supplier already exists") from exc
        return {"id": cur.lastrowid, **payload.model_dump()}

@app.patch("/products/{product_id}/classification", dependencies=[Depends(require("create"))])
def classify_product(product_id: int, payload: ProductClassification):
    with database() as db:
        if not db.execute("SELECT id FROM products WHERE id=?", (product_id,)).fetchone():
            raise HTTPException(404, "Product not found")
        try:
            db.execute("UPDATE products SET category_id=?,supplier_id=? WHERE id=?", (payload.category_id,payload.supplier_id,product_id))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(422, "Unknown category or supplier") from exc
        return dict(db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone())

@app.get("/reports/inventory.{extension}", dependencies=[Depends(require("report"))])
def professional_report(extension: Literal["xlsx", "pdf"]):
    from .reports import build_report
    with database() as db:
        rows = [dict(row) for row in db.execute("SELECT p.*,c.name AS category,s.name AS supplier FROM products p LEFT JOIN categories c ON p.category_id=c.id LEFT JOIN suppliers s ON p.supplier_id=s.id ORDER BY p.sku")]
    content, media = build_report(rows, extension)
    return Response(content=content, media_type=media, headers={"Content-Disposition": f"attachment; filename=inventory.{extension}"})

class InsightQuery(BaseModel):
    question: str = Field(min_length=1,max_length=500)
    language: Literal["es","en"] = "es"

@app.post("/insights", dependencies=[Depends(require("report"))])
def insights(payload: InsightQuery):
    from .insights import analyze
    with database() as db:
        return analyze(db,payload.question,payload.language)
