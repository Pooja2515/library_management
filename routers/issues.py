from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import BookIssue, Book, Member, Fine
from schemas import BookIssueCreate, BookIssueResponse

router = APIRouter(prefix="/issues", tags=["Book Issues"])

@router.post("/", response_model=BookIssueResponse)
def issue_book(issue: BookIssueCreate, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == issue.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    member = db.query(Member).filter(Member.id == issue.member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    if book.available_quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Book is not available"
        )
    if issue.due_date <= date.today():
        raise HTTPException(
            status_code=400,
            detail="Due date must be in the future"
        )
    new_issue = BookIssue(
        book_id=issue.book_id,
        member_id=issue.member_id,
        due_date=issue.due_date
    )
    book.available_quantity -= 1
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue

@router.get("/", response_model=list[BookIssueResponse])
def get_all_issues(db: Session = Depends(get_db)):
    return db.query(BookIssue).all()

@router.get("/{issue_id}", response_model=BookIssueResponse)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(BookIssue).filter(
        BookIssue.id == issue_id
    ).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Issue record not found"
        )
    return issue

@router.patch("/{issue_id}/return", response_model=BookIssueResponse)
def return_book(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(BookIssue).filter(
        BookIssue.id == issue_id
    ).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Issue record not found"
        )
    if issue.status == "Returned":
        raise HTTPException(
            status_code=400,
            detail="Book has already been returned"
        )
    book = db.query(Book).filter(
        Book.id == issue.book_id
    ).first()
    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )
    return_date = date.today()
    issue.return_date = return_date
    issue.status = "Returned"
    book.available_quantity += 1
    late_days = (return_date - issue.due_date).days
    if late_days > 0:
        fine_amount = late_days * 10
        existing_fine = db.query(Fine).filter(
            Fine.issue_id == issue.id
        ).first()
        if existing_fine:
            existing_fine.amount = fine_amount
            existing_fine.status = "Unpaid"
        else:
            new_fine = Fine(
                issue_id=issue.id,
                amount=fine_amount,
                status="Unpaid"
            )
            db.add(new_fine)
    db.commit()
    db.refresh(issue)
    return issue