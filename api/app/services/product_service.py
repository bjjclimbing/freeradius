class ProductService:

    def __init__(self, repo):
        self.repo = repo

    def create_time_product(self, name: str, seconds: int, rate: str):

        attrs = [
            {"attribute": "Session-Timeout", "value": seconds},
            {"attribute": "Max-All-Session", "value": seconds},
            {"attribute": "Mikrotik-Rate-Limit", "value": rate},
        ]

        self.repo.create_product(name, attrs)

        return {
            "product": name,
            "seconds": seconds,
            "rate": rate
        }