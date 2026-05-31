from fastapi import APIRouter

router = APIRouter(prefix="/sessions")

@router.get("/")
def list_sessions():
    return {"msg": "sessions endpoint"}