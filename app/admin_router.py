from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import get_db
from .deps import require_admin
from .auth_models import Role, BusinessElement, AccessRule, User
from .schemas import RoleCreate, RoleOut, BusinessElementCreate, BusinessElementOut, AccessRuleIn, AccessRuleOut, AssignRoleIn

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/roles", response_model=RoleOut, status_code=201)
def create_role(p: RoleCreate, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(Role).filter_by(name=p.name).first():
        raise HTTPException(status_code=409, detail="Role already exists")
    r = Role(name=p.name, description=p.description)
    db.add(r); db.commit(); db.refresh(r)
    return r

@router.get("/roles", response_model=list[RoleOut])
def list_roles(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Role).all()

@router.post("/elements", response_model=BusinessElementOut, status_code=201)
def create_element(p: BusinessElementCreate, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(BusinessElement).filter_by(code=p.code).first():
        raise HTTPException(status_code=409, detail="Element already exists")
    e = BusinessElement(code=p.code, name=p.name)
    db.add(e); db.commit(); db.refresh(e)
    return e

@router.get("/elements", response_model=list[BusinessElementOut])
def list_elements(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(BusinessElement).all()

@router.post("/rules", response_model=AccessRuleOut, status_code=201)
def create_rule(p: AccessRuleIn, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(AccessRule).filter_by(role_id=p.role_id, element_id=p.element_id).first():
        raise HTTPException(status_code=409, detail="Rule already exists")
    r = AccessRule(**p.model_dump())
    db.add(r); db.commit(); db.refresh(r)
    return r

@router.get("/rules", response_model=list[AccessRuleOut])
def list_rules(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(AccessRule).all()

@router.put("/rules/{rule_id}", response_model=AccessRuleOut)
def update_rule(rule_id: int, p: AccessRuleIn, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    r = db.query(AccessRule).get(rule_id)
    if not r:
        raise HTTPException(status_code=404, detail="Rule not found")
    for k, v in p.model_dump().items():
        setattr(r, k, v)
    db.add(r); db.commit(); db.refresh(r)
    return r

@router.post("/users/{user_id}/assign-role")
def assign_role(user_id: int, p: AssignRoleIn, _: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = db.query(User).get(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    role = db.query(Role).get(p.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    u.role_id = role.id
    db.add(u); db.commit()
    return {"detail": "ok"}
