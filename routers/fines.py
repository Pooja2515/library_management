from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Fine, BookIssue
from schemas import FineCreate, FineResponse

router = APIRouter(prefix="/fines", tags=["Fines"])


@router.post("/", response_model=FineResponse)
def create_fine(fine: FineCreate, db: Session = Depends(get_db)):
    issue = db.query(BookIssue).filter(
        BookIssue.id == fine.issue_id
    ).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Book issue not found"
        )
    existing_fine = db.query(Fine).filter(
        Fine.issue_id == fine.issue_id
    ).first()
    if existing_fine:
        raise HTTPException(
            status_code=400,
            detail="Fine already exists for this issue"
        )
    if fine.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Fine amount must be greater than zero"
        )
    new_fine = Fine(
        issue_id=fine.issue_id,
        amount=fine.amount
    )
    db.add(new_fine)
    db.commit()
    db.refresh(new_fine)
    return new_fine

@router.get("/", response_model=list[FineResponse])
def get_all_fines(db: Session = Depends(get_db)):
    return db.query(Fine).all()


@router.get("/{fine_id}", response_model=FineResponse)
def get_fine(fine_id: int, db: Session = Depends(get_db)):
    fine = db.query(Fine).filter(
        Fine.id == fine_id
    ).first()
    if not fine:
        raise HTTPException(
            status_code=404,
            detail="Fine not found"
        )
    return fine

@router.patch("/{fine_id}/pay", response_model=FineResponse)
def pay_fine(fine_id: int, db: Session = Depends(get_db)):
    fine = db.query(Fine).filter(
        Fine.id == fine_id
    ).first()
    if not fine:
        raise HTTPException(
            status_code=404,
            detail="Fine not found"
        )
    if fine.status == "Paid":
        raise HTTPException(
            status_code=400,
            detail="Fine is already paid"
        )
    fine.status = "Paid"
    db.commit()
    db.refresh(fine)
    return fine