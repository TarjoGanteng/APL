"""
entities/invoice.py
Entity class representing an Invoice generated after a successful checkout.
"""

import uuid
from datetime import datetime


class Invoice:
    """
    Represents a transaction invoice.

    Attributes:
        invoice_id (str): Unique identifier for the invoice.
        product_name (str): Name of the purchased product.
        quantity (int): Number of items purchased.
        total_price (float): Total price of the transaction.
        timestamp (str): Date and time when the invoice was generated.
    """

    def __init__(self, product_name: str, quantity: int, total_price: float):
        self.invoice_id = str(uuid.uuid4()).upper()[:12]
        self.product_name = product_name
        self.quantity = quantity
        self.total_price = total_price
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self) -> str:
        return (
            f"Invoice(id='{self.invoice_id}', product='{self.product_name}', "
            f"qty={self.quantity}, total={self.total_price})"
        )
