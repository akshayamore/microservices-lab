import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import httpx
from fastapi import Response

CATALOG_URL = os.getenv("CATALOG_URL", "http://catalog-svc:8000")

app = FastAPI(title="orders-svc", version="1.0.0")

class OrderItem(BaseModel):
    product_id: str
    qty: int

class CreateOrderRequest(BaseModel):
    items: List[OrderItem]

class CreateOrderResponse(BaseModel):
    total: float
    currency: str = "EUR"
    lines: List[dict]

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/orders", response_model=CreateOrderResponse)
async def create_order(body: CreateOrderRequest):
    if not body.items:
        raise HTTPException(status_code=400, detail="No items")

    total = 0.0
    lines = []
    timeout = httpx.Timeout(2.0, connect=1.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        for it in body.items:
            # Call catalog-svc synchronously
            r = await client.get(f"{CATALOG_URL}/products/{it.product_id}")
            if r.status_code == 404:
                raise HTTPException(status_code=400, detail=f"Invalid product {it.product_id}")
            r.raise_for_status()
            product = r.json()
            line_total = product["price"] * it.qty
            total += line_total
            lines.append({
                "product_id": it.product_id,
                "name": product["name"],
                "unit_price": product["price"],
                "qty": it.qty,
                "line_total": round(line_total, 2),
            })

    return CreateOrderResponse(total=round(total, 2), lines=lines)

@app.get("/orders")
def orders_get_info():
    return {
        "message": "Use POST /orders with JSON body: "
                   '{"items":[{"product_id":"p1","qty":2}]}'
    }