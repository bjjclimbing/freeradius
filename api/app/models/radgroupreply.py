from sqlalchemy import Column, String
from app.db.session import Base

class RadGroupReply(Base):
    __tablename__ = "radgroupreply"

    groupname = Column(String, primary_key=True)
    attribute = Column(String, primary_key=True)
    op = Column(String)
    value = Column(String)