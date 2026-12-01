from collections.abc import Callable


def checkout(amount: float, fee_policy: Callable[[float], float]) -> float:
    return amount + fee_policy(amount)


def no_fee(amount: float) -> float:
    return 0.0


def percentage_fee(rate: float) -> Callable[[float], float]:
    return lambda amount: amount * rate


assert checkout(100, no_fee) == 100
assert checkout(100, percentage_fee(0.03)) == 103
# Strategy: vary the policy without changing checkout's core algorithm.
