import uvicorn
from fastapi import FastAPI
from .routers import webhooks
from .logger import logger
from .config import settings

app = FastAPI(title="Multi-Channel API Hub", version="0.1.0")
app.include_router(webhooks.router, prefix="/api")

@app.on_event("startup")
async def startup():
    logger.info("Starting Multi-Channel API Hub")
    # initialize DB, caches, ML models, etc. (left as extension points)

@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down")

if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=True)
