from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token
from app.models.db_models import User
from app.models.schemas import UserCreate, Token
from app.core.rate_limiter import rate_limit

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/signup", dependencies=[Depends(rate_limit)])
def signup(user: UserCreate, db: Session = Depends(get_db)):
    try:
        hashed = hash_password(user.password)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    db_user = User(email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    return {"message": "User created"}

@router.post("/login", response_model=Token, dependencies=[Depends(rate_limit)])
def login(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": db_user.email})
    return {"access_token": token, "token_type": "bearer"}
