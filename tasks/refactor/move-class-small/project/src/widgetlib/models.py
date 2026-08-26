class Widget:
    """A single UI widget. See Widget for details on layout semantics."""

    def __init__(self, name, width=100, height=40):
        self.name = name
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height
