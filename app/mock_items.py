from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .db import get_db
from .deps import get_current_user
from .access import ensure_access
from .schemas import ItemCreate, ItemOut

router = APIRouter(prefix="/items", tags=["mock-items"])

_ITEMS: list[dict] = []
_NEXT_ID = 1

def _next_id() -> int:
    global _NEXT_ID
    nid = _NEXT_ID
    _NEXT_ID += 1
    return nid

@router.get("", response_model=list[ItemOut])
def list_items(db: Session = Depends(get_db), user=Depends(get_current_user)):
    visible = []
    for it in _ITEMS:
        try:
            ensure_access(db, user, "items", "read")
            visible.append(it)
        except Exception:
            try:
                ensure_access(db, user, "items", "read", owner_id=it["owner_id"])
                visible.append(it)
            except Exception:
                pass
    return visible

@router.post("", response_model=ItemOut, status_code=201)
def create_item(p: ItemCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    ensure_access(db, user, "items", "create")
    it = {"id": _next_id(), "title": p.title, "owner_id": user.id}
    _ITEMS.append(it)
    return it

@router.put("/{item_id}", response_model=ItemOut)
def update_item(item_id: int, p: ItemCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    for it in _ITEMS:
        if it["id"] == item_id:
            ensure_access(db, user, "items", "update", owner_id=it["owner_id"])
            it["title"] = p.title
            return it
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Item not found")

@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    for idx, it in enumerate(_ITEMS):
        if it["id"] == item_id:
            ensure_access(db, user, "items", "delete", owner_id=it["owner_id"])
            _ITEMS.pop(idx)
            return
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Item not found")
