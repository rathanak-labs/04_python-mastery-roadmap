from dataclasses import dataclass, field


@dataclass
class Cart:
    items: list[str] = field(default_factory=list)

    def add(self, item: str) -> None:
        if not item:
            raise ValueError("item cannot be empty")
        self.items.append(item)


first = Cart()
second = Cart()

first.add("book")
assert first.items == ["book"]
assert second.items == []
print(first, second)


# Construction, descriptors, methods, and cooperative MRO regression examples.
class ConstructionTrace:
    events: list[str]

    def __new__(cls, value: int):
        instance = super().__new__(cls)
        instance.events = ["new"]
        return instance

    def __init__(self, value: int) -> None:
        self.events.append("init")
        self.value = value


constructed = ConstructionTrace(7)
assert constructed.events == ["new", "init"]
assert constructed.value == 7


class ValidatedScore:
    def __init__(self, score: int) -> None:
        self.score = score

    @property
    def score(self) -> int:
        return self._score

    @score.setter
    def score(self, value: int) -> None:
        if not 0 <= value <= 100:
            raise ValueError("score must be between 0 and 100")
        self._score = value


score = ValidatedScore(80)
score.__dict__["score"] = -1
assert score.score == 80


class User:
    default_role = "reader"

    def __init__(self, name: str, role: str) -> None:
        self.name = name
        self.role = role

    @classmethod
    def guest(cls, name: str):
        return cls(name, cls.default_role)

    @staticmethod
    def normalize_name(name: str) -> str:
        return name.strip().title()


guest = User.guest("Ada")
assert guest.role == "reader"
assert User.normalize_name(" grace hopper ") == "Grace Hopper"


class Root:
    def label(self) -> str:
        return "root"


class Left(Root):
    def label(self) -> str:
        return "left -> " + super().label()


class Right(Root):
    def label(self) -> str:
        return "right -> " + super().label()


class Combined(Left, Right):
    def label(self) -> str:
        return "combined -> " + super().label()


assert Combined.mro() == [Combined, Left, Right, Root, object]
assert Combined().label() == "combined -> left -> right -> root"


@dataclass(frozen=True, slots=True)
class FrozenRecord:
    values: list[str] = field(default_factory=list)


record_one = FrozenRecord()
record_two = FrozenRecord()
record_one.values.append("mutable payload")
assert record_two.values == []
