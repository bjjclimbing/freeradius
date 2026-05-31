from sqlalchemy import Column, Integer, String
from app.db.session import Base

class Nas(Base):
    __tablename__ = "nas"

    id = Column(Integer, primary_key=True)

    nasname = Column(String)
    shortname = Column(String)
    type = Column(String)
    ports = Column(Integer)
    secret = Column(String)
    server = Column(String)
    community = Column(String)
    description = Column(String)