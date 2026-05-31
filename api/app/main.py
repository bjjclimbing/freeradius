from fastapi import FastAPI
from datetime import datetime

# Routers
from app.api.routes import users, products, nas
# cuando los tengas:
# from app.api.routes import products, sessions

app = FastAPI(
    title="Freeradius Products API",
    version="1.0.0"
)

# ---------- ROUTERS ----------
app.include_router(users.router)

# cuando existan:
app.include_router(products.router)
# app.include_router(sessions.router)
app.include_router(nas.router)

# ---------- HEALTHCHECK ----------
@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "freeradius-api",
        "time": datetime.utcnow().isoformat()
    }