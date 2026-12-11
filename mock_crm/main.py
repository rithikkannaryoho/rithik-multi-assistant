import os
import time

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Mock CRM")

CUSTOMERS = {
    1: {"id": 1, "name": "Arun", "plan": "Basic", "email": "arun@example.com", "city": "Chennai"},
    2: {"id": 2, "name": "Priya", "plan": "Premium", "email": "priya@example.com", "city": "Bengaluru"},
    3: {"id": 3, "name": "Rahul", "plan": "Standard", "email": "rahul@example.com", "city": "Pune"},
    4: {"id": 4, "name": "Meena", "plan": "Premium", "email": "meena@example.com", "city": "Coimbatore"},
    5: {"id": 5, "name": "Karthik", "plan": "Basic", "email": "karthik@example.com", "city": "Hosur"},
}

# Set CRM_DELAY=10 before starting to simulate a slow CRM (for the timeout test)
DELAY = float(os.getenv("CRM_DELAY", "0"))


@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    if DELAY:
        time.sleep(DELAY)
    customer = CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
    return customer