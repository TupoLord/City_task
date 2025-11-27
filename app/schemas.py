from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    password_repeat: str
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    email: EmailStr
    first_name: str | None
    last_name: str | None
    middle_name: str | None
    is_active: bool

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None

# --- RBAC/admin ---
class RoleCreate(BaseModel):
    name: str
    description: str | None = None

class RoleOut(BaseModel):
    id: int
    name: str
    description: str | None

    class Config:
        from_attributes = True

class BusinessElementCreate(BaseModel):
    code: str
    name: str

class BusinessElementOut(BaseModel):
    id: int
    code: str
    name: str

    class Config:
        from_attributes = True

class AccessRuleIn(BaseModel):
    role_id: int
    element_id: int
    read_permission: bool = False
    read_all_permission: bool = False
    create_permission: bool = False
    update_permission: bool = False
    update_all_permission: bool = False
    delete_permission: bool = False
    delete_all_permission: bool = False

class AccessRuleOut(AccessRuleIn):
    id: int

    class Config:
        from_attributes = True

class AssignRoleIn(BaseModel):
    role_id: int

# --- mock items ---
class ItemCreate(BaseModel):
    title: str

class ItemOut(BaseModel):
    id: int
    title: str
    owner_id: int
