from __future__ import annotations

from fastapi import FastAPI

from app.routers.students import router as students_router
from app.routers.tuition import router as tuition_router

app = FastAPI(title="PCCA App", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"ok": True}


app.include_router(students_router)
app.include_router(tuition_router)
