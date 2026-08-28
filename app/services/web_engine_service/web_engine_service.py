import uvicorn
from fastapi import FastAPI


class WebEngineService:
    def __init__(self):
        self.web_engine = FastAPI();

    def run(self):
        @self.web_engine.get("/")
        async def read_root():
            return {"message": "Hello, World!"}

        uvicorn.run(self.web_engine, host="0.0.0.0", port=8000)