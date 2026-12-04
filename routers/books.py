from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Book, Author, Category
from schemas import BookCreate, BookUpdate, BookResponse

router = APIRouter(
    prefix="/books",
    tags=["Books"]
)

@router.post("/", response_model=BookResponse)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    author = db.query(Author).filter(
        Author.id == book.author_id
    ).first()
    if not author:
        raise HTTPException(
            status_code=404,
            detail="Author not found"
        )
    category = db.query(Category).filter(
        Category.id == book.category_id
    ).first()
    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )
    existing_book = db.query(Book).filter(
        Book.isbn == book.isbn
    ).first()
    if existing_book:
        raise HTTPException(
            status_code=400,
            detail="Book with this ISBN already exists"
        )
    new_book = Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@router.get("/", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    books = db.query(Book).all()
    return books

@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()
    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )
    return book

@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()
    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )
    update_data = book_data.model_dump(exclude_unset=True)
    if "author_id" in update_data:
        if not db.query(Author).filter(
            Author.id == update_data["author_id"]
        ).first():
            raise HTTPException(status_code=404, detail="Author not found")
    if "category_id" in update_data:
        if not db.query(Category).filter(
            Category.id == update_data["category_id"]
        ).first():
            raise HTTPException(status_code=404, detail="Category not found")
    if "isbn" in update_data:
        duplicate = db.query(Book).filter(
            Book.isbn == update_data["isbn"],
            Book.id != book_id
        ).first()
        if duplicate:
            raise HTTPException(status_code=400, detail="ISBN already exists")
    for key, value in update_data.items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book

@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()
    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    db.delete(book)
    db.commit()
    return {
        "message": "Book deleted successfully"
    }

@router.get("/search/")
def search_books(
    title: str,
    db: Session = Depends(get_db)
):
    books = db.query(Book).filter(
        Book.title.ilike(f"%{title}%")
    ).all()
    if not books:
        raise HTTPException(
            status_code=404,
            detail="No books found"
        )
    return books

@router.get("/pagination/")
def get_books_pagination(
    page: int = 1,
    limit: int = 2,
    db: Session = Depends(get_db)
):
    if page < 1 or limit < 1:
        raise HTTPException(
            status_code=400,
            detail="Page and limit must be greater than zero"
        )
    books = db.query(Book).offset(
        (page - 1) * limit
    ).limit(limit).all()
    total_books = db.query(Book).count()
    return {
        "page": page,
        "limit": limit,
        "total_books": total_books,
        "books": books
    }
