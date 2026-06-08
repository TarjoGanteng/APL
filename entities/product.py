"""
entities/product.py
Entity class representing a Product in the Flash Sale system.
"""


class Product:
    """
    Represents a product in the catalog.

    Attributes:
        id (str): Unique identifier for the product.
        name (str): Name of the product.
        price (float): Price of the product.
        stock (int): Available stock quantity.
    """

    def __init__(self, id: str, name: str, price: float, stock: int):
        self.id = id
        self.name = name
        self.price = price
        self.stock = stock

    def __repr__(self) -> str:
        return (
            f"Product(id='{self.id}', name='{self.name}', "
            f"price={self.price}, stock={self.stock})"
        )
