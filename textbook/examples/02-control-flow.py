def classify_score(score: int) -> str:
    if not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    return "Needs improvement"


scores = [95, 82, 71, 55]
for index, score in enumerate(scores, start=1):
    print(index, classify_score(score))

commands = [("move", 2, 3), ("quit",)]
for command in commands:
    match command:
        case ("move", x, y):
            print(f"Move to {x}, {y}")
        case ("quit",):
            print("Exit")
        case _:
            print("Unknown command")
