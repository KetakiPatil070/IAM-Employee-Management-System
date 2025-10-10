from fastapi import FastAPI
from db import Base, engine
from routers import emps
from logger_config import setup_logger
import model

logger = setup_logger()

app = FastAPI(title="Employee Management System")
Base.metadata.create_all(bind=engine)
app.include_router(emps.router)

@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {"message": "Welcome to Employee Management System"}