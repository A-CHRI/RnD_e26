class Item:
    def __init__(self, id: str):
        self.id: str = id

    def __eq__(self, other):
        return self.id == other.id

    @classmethod
    def industrial_diamond(cls):
        return Item("industrial_diamond")