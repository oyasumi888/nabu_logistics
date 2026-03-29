from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import limiter
from app.core.security import create_access_token, generate_2fa_code, verify_password
from app.db.session import get_db
from app.models.domain import TokenAcceso, Usuario
from app.schemas.token import Token, Verify2FA



router = APIRouter(tags=["Authentication"])


@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token | dict[str, str]:
    user = db.query(Usuario).filter(Usuario.correo == form_data.username).first()
    if user is None or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user.usa_2fa:
        code = generate_2fa_code()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
        token_row = TokenAcceso(
            id_usuario=user.id_usuario,
            codigo=code,
            fecha_expiracion=expires_at,
            usado=False,
        )
        db.add(token_row)
        db.commit()
        print(f"SIMULATED EMAIL TO: {user.correo} - CODE: {code}")
        return {"message": "2FA required", "email": user.correo}

    access_token = create_access_token(
        data={"sub": user.correo},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=access_token, token_type="bearer")


@router.post("/verify-2fa")
def verify_2fa(
    payload: Verify2FA,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    user = db.query(Usuario).filter(Usuario.correo == payload.email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_row = (
        db.query(TokenAcceso)
        .filter(
            TokenAcceso.id_usuario == user.id_usuario,
            TokenAcceso.codigo == payload.code,
        )
        .first()
    )
    if token_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or incorrect code",
            headers={"WWW-Authenticate": "Bearer"},
        )

    now = datetime.now(timezone.utc)
    expires = token_row.fecha_expiracion

    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
  
    if token_row.usado:
        raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Code already used",
        headers={"WWW-Authenticate": "Bearer"},
        )
    if expires <= now:
        db.delete(token_row) 
        db.commit()
        raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Code expired",
        headers={"WWW-Authenticate": "Bearer"},
        )

    db.delete(token_row)
    db.commit()

    access_token = create_access_token(
        data={"sub": user.correo},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return {"access_token": access_token, "token_type": "bearer"}
