from fastapi import FastAPI
from sqlalchemy.orm import Session
from .db import Base, engine, SessionLocal
from .auth_models import Role, BusinessElement, AccessRule, User
from .auth_router import router as auth_router
from .admin_router import router as admin_router
from .mock_items import router as items_router
from .security import hash_password
from .cities_router import router as cities_router
from fastapi import Depends
from .deps import get_current_user


app = FastAPI(
    title="Auth + RBAC Demo",
    description="Регистрация, логин/логаут, soft-delete, роли/правила, 401/403, мок-объекты.",
    version="1.0.0",
)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    seed()

def seed():
    db: Session = SessionLocal()
    try:
        admin = db.query(Role).filter_by(name="admin").first()
        if not admin:
            admin = Role(name="admin", description="Administrator")
            db.add(admin)
        user_role = db.query(Role).filter_by(name="user").first()
        if not user_role:
            user_role = Role(name="user", description="Regular user")
            db.add(user_role)
        db.commit()

        for code, name in [("users", "Users"), ("rules", "Rules"), ("items", "Items")]:
            if not db.query(BusinessElement).filter_by(code=code).first():
                db.add(BusinessElement(code=code, name=name))
        db.commit()

        elems = {e.code: e for e in db.query(BusinessElement).all()}

        # admin — полный доступ
        for e in elems.values():
            if not db.query(AccessRule).filter_by(role_id=admin.id, element_id=e.id).first():
                db.add(AccessRule(
                    role_id=admin.id, element_id=e.id,
                    read_permission=True, read_all_permission=True,
                    create_permission=True,
                    update_permission=True, update_all_permission=True,
                    delete_permission=True, delete_all_permission=True
                ))
        db.commit()

        if not db.query(AccessRule).filter_by(role_id=user_role.id, element_id=elems["items"].id).first():
            db.add(AccessRule(
                role_id=user_role.id, element_id=elems["items"].id,
                read_permission=True, read_all_permission=False,
                create_permission=True,
                update_permission=True, update_all_permission=False,
                delete_permission=True, delete_all_permission=False
            ))
        db.commit()

        if not db.query(User).filter_by(email="admin@local").first():
            db.add(User(
                email="admin@local",
                password_hash=hash_password("admin123"),
                is_active=True, token_version=0,
                role_id=admin.id,
                first_name="Admin", last_name="User"
            ))
            db.commit()
    finally:
        db.close()

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(items_router)
app.include_router(cities_router, dependencies=[Depends(get_current_user)])
