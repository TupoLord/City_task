from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import get_db
from .auth_models import User, Role
from .security import hash_password, verify_password, create_access_token, increment_token_version
from .deps import get_current_user
from .schemas import RegisterRequest, TokenResponse, UserOut, UserUpdate

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=201)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if req.password != req.password_repeat:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    email = req.email.lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    # роль по умолчанию: user
    user_role = db.query(Role).filter_by(name="user").first()
    if not user_role:
        raise HTTPException(status_code=500, detail="Default role missing")

    u = User(
        email=email,
        password_hash=hash_password(req.password),
        first_name=req.first_name, last_name=req.last_name, middle_name=req.middle_name,
        is_active=True, token_version=0, role_id=user_role.id
    )
    db.add(u); db.commit(); db.refresh(u)
    return u

@router.post("/login", response_model=TokenResponse)
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=email.lower()).first()
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(user=user)
    return TokenResponse(access_token=token)

@router.post("/logout")
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    increment_token_version(db, user)
    return {"detail": "Logged out"}

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@router.put("/me", response_model=UserOut)
def update_me(p: UserUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for field in ("first_name", "last_name", "middle_name"):
        val = getattr(p, field)
        if val is not None:
            setattr(user, field, val)
    db.add(user); db.commit(); db.refresh(user)
    return user

@router.delete("/me", status_code=204)
def soft_delete_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.is_active = False
    increment_token_version(db, user)
    return
