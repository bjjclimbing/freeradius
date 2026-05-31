from app.models.radgroupreply import RadGroupReply

class ProductRepository:

    def __init__(self, db):
        self.db = db

    def create_product(self, groupname: str, attrs: list):
        for attr in attrs:
            row = RadGroupReply(
                groupname=groupname,
                attribute=attr["attribute"],
                op=":=",
                value=str(attr["value"])
            )
            self.db.add(row)

        self.db.commit()