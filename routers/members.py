from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Member
from schemas import MemberCreate, MemberUpdate, MemberResponse

router = APIRouter(prefix="/members", tags=["Members"])

@router.post("/", response_model=MemberResponse)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    existing_member = db.query(Member).filter(
        Member.email == member.email
    ).first()
    if existing_member:
        raise HTTPException(
            status_code=400,
            detail="Member with this email already exists"
        )
    new_member = Member(**member.model_dump())
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    return new_member

@router.get("/", response_model=list[MemberResponse])
def get_members(db: Session = Depends(get_db)):
    return db.query(Member).all()

@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(Member).filter(
        Member.id == member_id
    ).first()
    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )
    return member

@router.put("/{member_id}", response_model=MemberResponse)
def update_member(
    member_id: int,
    member_data: MemberUpdate,
    db: Session = Depends(get_db)
):
    member = db.query(Member).filter(
        Member.id == member_id
    ).first()
    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )
    update_data = member_data.model_dump(exclude_unset=True)
    if "email" in update_data:
        existing_email = db.query(Member).filter(
            Member.email == update_data["email"],
            Member.id != member_id
        ).first()
        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )
    for key, value in update_data.items():
        setattr(member, key, value)
    db.commit()
    db.refresh(member)
    return member

@router.delete("/{member_id}")
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(Member).filter(
        Member.id == member_id
    ).first()
    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )
    db.delete(member)
    db.commit()
    return {"message": "Member deleted successfully"}