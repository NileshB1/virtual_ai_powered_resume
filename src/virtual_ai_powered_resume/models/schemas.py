from pydantic import BaseModel


class UserQuery(BaseModel):
    message: str


class AIResponse(BaseModel):
    response: str
    safe: bool = True
