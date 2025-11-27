from fastapi import HTTPException
from sqlalchemy.orm import Session
from .auth_models import AccessRule, BusinessElement, User

def _get_rule(db: Session, role_id: int, element_code: str) -> AccessRule | None:
    return (
        db.query(AccessRule)
        .join(BusinessElement, AccessRule.element_id == BusinessElement.id)
        .filter(AccessRule.role_id == role_id, BusinessElement.code == element_code)
        .one_or_none()
    )

def ensure_access(
    db: Session, user: User, element_code: str, action: str, *, owner_id: int | None = None
) -> None:
    if not user.role:
        raise HTTPException(status_code=403, detail="No role")

    rule = _get_rule(db, user.role.id, element_code)
    if not rule:
        raise HTTPException(status_code=403, detail="No rules for this role/element")

    def own_ok(flag: bool) -> bool:
        return bool(flag and owner_id is not None and owner_id == user.id)

    if action == "read":
        if rule.read_all_permission or own_ok(rule.read_permission):
            return
    elif action == "create":
        if rule.create_permission:
            return
    elif action == "update":
        if rule.update_all_permission or own_ok(rule.update_permission):
            return
    elif action == "delete":
        if rule.delete_all_permission or own_ok(rule.delete_permission):
            return
    else:
        raise HTTPException(status_code=400, detail="Unknown action")

    raise HTTPException(status_code=403, detail="Forbidden")
