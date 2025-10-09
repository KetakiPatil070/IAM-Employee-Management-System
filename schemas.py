
from pydantic import BaseModel
from typing import List, Optional

class AddressBase(BaseModel):
    address: str

class AddressCreate(AddressBase):
    pass

class Address(AddressBase):
    id: int
    class Config:
        orm_mode = True

class EmployeeBase(BaseModel):
    name: str
    gmail: str
    password: str

class EmployeeCreate(EmployeeBase):
    addresses: List[AddressCreate]

class Employee(EmployeeBase):
    id: int
    addresses: List[Address] = []
    class Config:
        orm_mode = True
