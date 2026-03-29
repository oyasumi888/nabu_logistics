from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    correo: EmailStr
    password_hash: str = Field(
        ...,
        min_length=1,
        description="Plain password from the client; hashed with bcrypt before persisting to Password_Hash",
    )
    nombre_completo: str = Field(..., max_length=100)
    id_rol: int | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_usuario: int
    correo: str
    nombre_completo: str
    id_rol: int | None
    usa_2fa: bool
    activo: bool
