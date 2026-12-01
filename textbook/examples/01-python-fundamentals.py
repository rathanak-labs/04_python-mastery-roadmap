from decimal import Decimal

scores = [70, 80]
alias = scores
snapshot = scores.copy()

alias.append(90)
snapshot.append(100)

assert scores == [70, 80, 90]
assert snapshot == [70, 80, 100]
assert scores is alias
assert scores is not snapshot

# Decimal is appropriate for decimal currency arithmetic.
price = Decimal("19.99")
tax_rate = Decimal("0.08")
total = price * (Decimal("1") + tax_rate)
print(scores, snapshot, total)
