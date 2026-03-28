from lib.utils import say_hi


def greet_everyone(people: list[str]):
    for p in people:
        say_hi(p)
