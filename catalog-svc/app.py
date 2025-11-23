from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="catalog-svc", version="1.0.0")

class Product(BaseModel):
    id: str
    name: str
    price: float

# In-memory “DB” for demo. Replace with Postgres later if you like.
DB: Dict[str, Product] = {
    "p1": Product(id="p1", name="USB-C Cable", price=9.99),
    "p2": Product(id="p2", name="Wireless Mouse", price=24.50),
}

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.get("/products/{pid}", response_model=Product)
def get_product(pid: str):
    product = DB.get(pid)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
