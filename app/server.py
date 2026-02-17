"""Agent VCR server."""

import uvicorn
from fastapi import FastAPI
from pkg.api.routes import router

app = FastAPI(title="Agent VCR", version="0.1.0")
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("app.server:app", host="0.0.0.0", port=8300, reload=True)
