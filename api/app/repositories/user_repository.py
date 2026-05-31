from app.models.radcheck import RadCheck

class UserRepository:

    def __init__(self, db):
        self.db = db

    def get_user_attributes(self, username: str):
        return (
            self.db.query(RadCheck)
            .filter(RadCheck.username == username)
            .all()
        )
    
    def create_user(self, username: str, password: str):
        user = RadCheck(
            username=username,
            attribute="Cleartext-Password",
            op=":=",
            value=password
        )
        self.db.add(user)
        self.db.commit()