class UserService:

    def __init__(self, repository):
        self.repository = repository

    def get_user(self, username: str):
        data = self.repository.get_user_attributes(username)

        if not data:
            return None

        return [
            {
                "attribute": r.attribute,
                "op": r.op,
                "value": r.value
            }
            for r in data
        ]