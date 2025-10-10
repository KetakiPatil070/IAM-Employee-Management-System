from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from loguru import logger
import sys
import os
from db import SessionLocal
import model, schemas

# =============================
# LOGGING CONFIGURATION
# =============================

# Ensure 'logs' directory exists relative to project root
LOG_DIR = os.path.join(os.getcwd(), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Remove default loguru handlers to avoid duplicates
logger.remove()

# Console logging (pretty colors, timestamps)
logger.add(
    sys.stderr,
    level="INFO",
    colorize=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}",
)

# File logging (rotates automatically at 500 KB)
logger.add(
    os.path.join(LOG_DIR, "app.log"),
    rotation="500 KB",
    level="INFO",
    enqueue=True,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
)

# =============================
# ROUTER SETUP
# =============================

router = APIRouter(prefix="/employees", tags=["Employees"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =============================
# ROUTES
# =============================

@router.get("/", response_model=list[schemas.Employee])
def get_employees(db: Session = Depends(get_db)):
    try:
        logger.info("Fetching all employees and addresses")
        employees = db.query(model.Employee).all()
        logger.info(f"Fetched {len(employees)} employees successfully")
        return employees
    except Exception as e:
        logger.error(f"Error fetching employees: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching employees")


@router.post("/", response_model=schemas.Employee)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    try:
        logger.info(f"Creating employee: {employee.name}")
        new_emp = model.Employee(
            name=employee.name, gmail=employee.gmail, password=employee.password
        )
        db.add(new_emp)
        db.commit()
        db.refresh(new_emp)

        for addr in employee.addresses:
            new_addr = model.Address(employee_id=new_emp.id, address=addr.address)
            db.add(new_addr)
        db.commit()
        db.refresh(new_emp)

        logger.info(f"Employee created successfully with ID {new_emp.id}")
        return new_emp
    except Exception as e:
        logger.error(f"Error creating employee: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Error creating employee")


@router.put("/{emp_id}", response_model=schemas.Employee)
def update_employee(emp_id: int, employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    try:
        logger.info(f"Updating employee ID {emp_id}")
        emp = db.query(model.Employee).filter(model.Employee.id == emp_id).first()
        if not emp:
            logger.warning(f"Employee ID {emp_id} not found")
            raise HTTPException(status_code=404, detail="Employee not found")

        emp.name = employee.name
        emp.gmail = employee.gmail
        emp.password = employee.password

        db.query(model.Address).filter(model.Address.employee_id == emp_id).delete()
        for addr in employee.addresses:
            new_addr = model.Address(employee_id=emp.id, address=addr.address)
            db.add(new_addr)

        db.commit()
        db.refresh(emp)
        logger.info(f"Employee ID {emp_id} updated successfully")
        return emp
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating employee: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Error updating employee")


@router.delete("/{emp_id}")
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    try:
        logger.info(f"Deleting employee ID {emp_id}")
        emp = db.query(model.Employee).filter(model.Employee.id == emp_id).first()
        if not emp:
            logger.warning(f"Employee ID {emp_id} not found")
            raise HTTPException(status_code=404, detail="Employee not found")

        db.delete(emp)
        db.commit()
        logger.info(f"Employee ID {emp_id} deleted successfully")
        return {"message": "Employee deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting employee: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Error deleting employee")
