from pydantic import BaseModel
from uuid import UUID

from .domain.entities import User


class CreateUserRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str
    shipping_address: str | None = None


class CreateUserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: str
    shipping_address: str | None

    @classmethod
    def from_domain(cls, user: User) -> "CreateUserResponse":
        return cls(
            id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            shipping_address=user.shipping_address,
        )
