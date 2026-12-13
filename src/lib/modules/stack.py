from lib.modules.item import Item

class Stack:
    def __init__(self, item: Item, amount: int):
        self.item: Item = item
        self.amount: int = amount
