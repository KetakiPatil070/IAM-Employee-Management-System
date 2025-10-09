
from fastapi import FastAPI
from db import Base, engine
import model
from routers import emps

app = FastAPI(title="Employee Management System")

Base.metadata.create_all(bind=engine)

app.include_router(emps.router)

@app.get("/")
def root():
    return {"message": "Welcome to Employee Management System"}
