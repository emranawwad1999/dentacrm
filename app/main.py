# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .db import init_db
from .routers.doctors import router as doctors_router

app = FastAPI(title="X-Clinicot API")

@app.on_event("startup")
def _startup():
    init_db()

app.mount("/app", StaticFiles(directory="static", html=True), name="app")

@app.get("/healthz")
def health():
    return {"status": "ok"}

app.include_router(doctors_router)
