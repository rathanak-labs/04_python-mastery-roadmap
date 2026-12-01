from contextlib import contextmanager


@contextmanager
def managed_value(value):
    print("acquire")
    try:
        yield value
    finally:
        print("release")


with managed_value("resource") as resource:
    assert resource == "resource"
