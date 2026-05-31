from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService

router = APIRouter(prefix="/users")

@router.get("/{username}")
def get_user(username: str, db: Session = Depends(get_db)):
    repo = UserRepository(db)
    service = UserService(repo)

    user = service.get_user(username)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "username": username,
        "attributes": user
    }


from pydantic import BaseModel

class CreateUserRequest(BaseModel):
    username: str
    password: str


@router.post("")
def create_user(body: CreateUserRequest, db: Session = Depends(get_db)):
    repo = UserRepository(db)

    # comprobar si existe
    existing = repo.get_user_attributes(body.username)
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    repo.create_user(body.username, body.password)

    return {"message": "User created", "username": body.username}