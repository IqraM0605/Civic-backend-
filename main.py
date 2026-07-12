from fastapi import FastAPI
from app.database import engine, Base
from app.models import Camera
from app.routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Civic backend is running"}
