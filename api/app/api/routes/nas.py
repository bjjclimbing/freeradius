from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.repositories.nas_repository import NasRepository
from app.services.nas_service import NasService

router = APIRouter(prefix="/nas", tags=["nas"])


class CreateNasRequest(BaseModel):
    nasname: str
    shortname: str
    secret: str
    description: str | None = None


@router.post("")
def create_nas(
    body: CreateNasRequest,
    db: Session = Depends(get_db)
):

    repo = NasRepository(db)
    service = NasService(repo)

    nas = service.create_nas(
        nasname=body.nasname,
        shortname=body.shortname,
        secret=body.secret,
        description=body.description
    )

    return {
        "id": nas.id,
        "nasname": nas.nasname,
        "shortname": nas.shortname
    }
@router.get("")
def list_nas(db: Session = Depends(get_db)):

    repo = NasRepository(db)
    service = NasService(repo)

    return service.get_all()

@router.get("/search")
def search_nas(
    q: str,
    db: Session = Depends(get_db)
):

    repo = NasRepository(db)
    service = NasService(repo)

    return service.search(q)