import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="gitops-demo")
Instrumentator().instrument(app).expose(app)  # เพิ่ม /metrics ให้ Prometheus


@app.get("/")
def root():
    return {"service": "gitops-demo", "version": os.getenv("APP_VERSION", "dev")}


@app.get("/healthz")  # liveness: process ยังไม่ตาย
def healthz():
    return {"status": "ok"}


@app.get("/readyz")  # readiness: พร้อมรับ traffic ไหม
def readyz():
    if os.getenv("FAIL_READY") == "1":
        return JSONResponse(status_code=503, content={"ready": False})
    return {"ready": True}
