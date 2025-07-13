from pydantic import BaseModel
from datetime import datetime

class InspirationBase(BaseModel):
    idea: str
    blueprint: str

class InspirationCreate(InspirationBase):
    pass

class Inspiration(InspirationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True 