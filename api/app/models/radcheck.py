from sqlalchemy import Column, String
from app.db.session import Base

class RadCheck(Base):
    __tablename__ = "radcheck"

    username = Column(String, primary_key=True)
    attribute = Column(String, primary_key=True)
    op = Column(String)
    value = Column(String)