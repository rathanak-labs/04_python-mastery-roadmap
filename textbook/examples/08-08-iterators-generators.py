def running_totals(values):
    total = 0
    for value in values:
        total += value
        yield total


assert list(running_totals([2, 3, 5])) == [2, 5, 10]
