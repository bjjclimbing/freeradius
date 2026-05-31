from app.models.nas import Nas
from sqlalchemy import or_
class NasRepository:

    def __init__(self, db):
        self.db = db

    def create(
        self,
        nasname,
        shortname,
        secret,
        nas_type="mikrotik",
        ports=1812,
        server=None,
        description=None
    ):

        nas = Nas(
            nasname=nasname,
            shortname=shortname,
            type=nas_type,
            ports=ports,
            secret=secret,
            server=server,
            description=description
        )

        self.db.add(nas)
        self.db.commit()

        return nas

    def get_all(self):
        return self.db.query(Nas).order_by(Nas.id).all()

    def search(self, text):
        return (
            self.db.query(Nas)
            .filter(
                or_(
                    Nas.nasname.ilike(f"%{text}%"),
                    Nas.shortname.ilike(f"%{text}%"),
                    Nas.description.ilike(f"%{text}%")
                )
            )
            .all()
        )

    def get_by_id(self, nas_id):
        return (
            self.db.query(Nas)
            .filter(Nas.id == nas_id)
            .first()
        )

    def delete(self, nas_id):
        nas = self.get_by_id(nas_id)

        if nas:
            self.db.delete(nas)
            self.db.commit()

        return nas

    def update(self, nas_id, data):
        nas = self.get_by_id(nas_id)

        if not nas:
            return None

        for key, value in data.items():
            setattr(nas, key, value)

        self.db.commit()
        self.db.refresh(nas)

        return nas