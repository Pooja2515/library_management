from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Author, Category, Book, Member, BookIssue, Fine

router = APIRouter(prefix="/reports", tags=["Library Reports"])

@router.get("/")
def library_reports(db: Session = Depends(get_db)):
    total_authors = db.query(Author).count()
    total_categories = db.query(Category).count()
    total_books = db.query(Book).count()
    total_members = db.query(Member).count()

    total_issued_books = db.query(BookIssue).filter(
        BookIssue.status == "Issued"
    ).count()

    total_returned_books = db.query(BookIssue).filter(
        BookIssue.status == "Returned"
    ).count()

    total_fines = db.query(Fine).count()

    paid_fines = db.query(Fine).filter(
        Fine.status == "Paid"
    ).count()

    unpaid_fines = db.query(Fine).filter(
        Fine.status == "Unpaid"
    ).count()

    total_amount_collected = db.query(Fine).filter(
        Fine.status == "Paid"
    ).with_entities(Fine.amount).all()

    collected_amount = sum(
        amount[0] for amount in total_amount_collected
    )

    return {
        "total_authors": total_authors,
        "total_categories": total_categories,
        "total_books": total_books,
        "total_members": total_members,
        "total_issued_books": total_issued_books,
        "total_returned_books": total_returned_books,
        "total_fines": total_fines,
        "paid_fines": paid_fines,
        "unpaid_fines": unpaid_fines,
        "total_amount_collected": collected_amount
    }