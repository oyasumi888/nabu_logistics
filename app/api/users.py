from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import get_password_hash
from app.db.session import get_db
from app.models.domain import Usuario
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserCreate, db: Session = Depends(get_db)) -> UserResponse:
    db_user = Usuario(
        correo=user_in.correo,
        password_hash=get_password_hash(user_in.password_hash),
        nombre_completo=user_in.nombre_completo,
        id_rol=user_in.id_rol,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not create user (email may already exist, or role is invalid).",
        ) from None
    db.refresh(db_user)
    return db_user


@router.get("/me", response_model=UserResponse)
def read_me(current_user: Usuario = Depends(get_current_user)) -> UserResponse:
    return current_user
