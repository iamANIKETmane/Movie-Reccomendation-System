from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.models.users import User as UserModel
from app.schemas.users import User as UserSchema, UserCreate
from app import crud
from app.dependencies import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=List[UserSchema])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_users(db, skip=skip, limit=limit)

@router.post("/", response_model=UserSchema)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, user)
