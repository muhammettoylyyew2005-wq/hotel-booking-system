from fastapi import FastAPI
from app.api import v1

app = FastAPI(title="Hotel Booking System – СРС 2")

app.include_router(v1.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Hotel Booking API is running!"}