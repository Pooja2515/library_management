from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date

class BookCreate(BaseModel):
    title: str
    isbn: str
    quantity: int
    available_quantity: int
    author_id: int
    category_id: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    isbn: Optional[str] = None
    quantity: Optional[int] = None
    available_quantity: Optional[int] = None
    author_id: Optional[int] = None
    category_id: Optional[int] = None

class BookResponse(BaseModel):
    id: int
    title: str
    isbn: str
    quantity: int
    available_quantity: int
    author_id: Optional[int] = None
    category_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class AuthorCreate(BaseModel):
    name: str
    country: Optional[str] = None

class AuthorUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None

class AuthorResponse(BaseModel):
    id: int
    name: str
    country: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class MemberCreate(BaseModel):
    name: str
    email: str
    phone: str
    address: Optional[str] = None

class MemberUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class MemberResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    address: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class BookIssueCreate(BaseModel):
    book_id: int
    member_id: int
    due_date: date

class BookIssueResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    issue_date: date
    due_date: date
    return_date: Optional[date] = None
    status: str
    model_config = ConfigDict(from_attributes=True)

class FineCreate(BaseModel):
    issue_id: int
    amount: float

class FineResponse(BaseModel):
    id: int
    issue_id: int
    amount: float
    status: str
    model_config = ConfigDict(from_attributes=True)