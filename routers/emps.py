
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db import SessionLocal
import model, schemas

router = APIRouter(prefix="/employees", tags=["Employees"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=list[schemas.Employee])
def get_employees(db: Session = Depends(get_db)):
    return db.query(model.Employee).all()

@router.post("/", response_model=schemas.Employee)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    new_emp = model.Employee(name=employee.name, gmail=employee.gmail, password=employee.password)
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)

    for addr in employee.addresses:
        new_addr = model.Address(employee_id=new_emp.id, address=addr.address)
        db.add(new_addr)
    db.commit()
    db.refresh(new_emp)
    return new_emp

@router.put("/{emp_id}", response_model=schemas.Employee)
def update_employee(emp_id: int, employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    emp = db.query(model.Employee).filter(model.Employee.id == emp_id).first()
    if not emp:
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
    return emp

@router.delete("/{emp_id}")
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(model.Employee).filter(model.Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.delete(emp)
    db.commit()
    return {"message": "Employee deleted successfully"}
