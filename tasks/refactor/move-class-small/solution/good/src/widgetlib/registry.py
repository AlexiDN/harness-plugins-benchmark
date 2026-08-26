from widgetlib.components import Component as W


class Registry:
    """Keeps track of widgets by name.

    Built on top of Component; every entry is a Component instance.
    """

    def __init__(self):
        self._items = {}

    def add(self, name, width=100, height=40):
        self._items[name] = W(name, width=width, height=height)
        return self._items[name]

    def get(self, name):
        return self._items[name]

    def total_area(self):
        return sum(w.area() for w in self._items.values())
