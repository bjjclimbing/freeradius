class NasService:

    def __init__(self, repo):
        self.repo = repo

    def create_nas(
        self,
        nasname,
        shortname,
        secret,
        nas_type="mikrotik",
        ports=1812,
        server=None,
        description=None
    ):
        return self.repo.create(
            nasname,
            shortname,
            secret,
            nas_type,
            ports,
            server,
            description
        )
    def get_all(self):
        return self.repo.get_all()

    def search(self, text):
        return self.repo.search(text)

    def get_by_id(self, nas_id):
        return self.repo.get_by_id(nas_id)

    def delete(self, nas_id):
        return self.repo.delete(nas_id)

    def update(self, nas_id, data):
        return self.repo.update(nas_id, data)