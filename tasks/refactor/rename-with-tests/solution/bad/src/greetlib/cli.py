from greetlib.core import build_greeting


def render(name, formal=False):
    return build_greeting(name, formal=formal)
