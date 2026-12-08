import os
from pathlib import Path
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .main import app as api, database
from .security import hash_password
from .demo import seed

def initialize():
    password = os.environ["AEVYRON_ADMIN_PASSWORD"]
    with database() as db:
        db.execute("INSERT OR IGNORE INTO users VALUES(?,?,?)", ("admin", hash_password(password), "admin"))
        db.execute("INSERT OR IGNORE INTO users VALUES(?,?,?)", ("guest", hash_password("AevyronDemo2026!"), "guest"))
        empty = not db.execute("SELECT 1 FROM products LIMIT 1").fetchone()
    if empty:
        seed()

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/api", api)
app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent / "static", html=True))

if __name__ == "__main__":
    initialize()
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
