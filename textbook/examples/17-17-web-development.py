# Framework-independent request validation/service boundary example.
from dataclasses import dataclass


@dataclass(frozen=True)
class CreateUserRequest:
    email: str


def create_user(request: CreateUserRequest) -> dict[str, str]:
    email = request.email.strip().casefold()
    if "@" not in email:
        raise ValueError("email must contain @")
    return {"email": email, "status": "created"}


assert create_user(CreateUserRequest(" ADA@example.com "))["email"] == "ada@example.com"
# A web framework route should call this service after parsing/authenticating the request.
