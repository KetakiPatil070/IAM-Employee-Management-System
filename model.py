
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    gmail = Column(String, unique=True, index=True)
    password = Column(String)

    addresses = relationship("Address", back_populates="owner", cascade="all, delete")

class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    address = Column(String, index=True)

    owner = relationship("Employee", back_populates="addresses")