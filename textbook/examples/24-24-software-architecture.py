from typing import Protocol


class UserRepository(Protocol):
    def save(self, email: str) -> None: ...


class RegisterUser:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def execute(self, email: str) -> None:
        normalized = email.strip().casefold()
        if "@" not in normalized:
            raise ValueError("invalid email")
        self.repository.save(normalized)


class InMemoryUsers:
    def __init__(self):
        self.saved = []

    def save(self, email: str) -> None:
        self.saved.append(email)


repo = InMemoryUsers()
RegisterUser(repo).execute(" ADA@example.com ")
assert repo.saved == ["ada@example.com"]
