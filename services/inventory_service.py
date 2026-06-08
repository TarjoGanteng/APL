"""
services/inventory_service.py

Transaction Domain Service.
Manages stock checking, locking, and reduction to prevent overselling.
"""

from entities.product import Product
from repository.product_repository_proxy import ProductRepositoryProxy


class InventoryService:
    """
    Manages product stock operations for the Transaction Domain.

    Responsibilities:
      - Check available stock before purchase.
      - Lock stock to prevent concurrent overselling.
      - Reduce stock after successful payment.

    Uses ProductRepositoryProxy for all data access (consistent with ADR-003).
    """

    def __init__(self, proxy: ProductRepositoryProxy):
        self._proxy = proxy
        # In-memory lock registry: product_id -> locked_quantity
        self._locks: dict[str, int] = {}

    def check_stock(self, product_id: str, quantity: int) -> bool:
        """
        Check whether the requested quantity is available.
        Returns True if sufficient stock exists (accounting for locks).
        """
        product = self._proxy.find_by_id(product_id)
        if not product:
            return False

        locked = self._locks.get(product_id, 0)
        available = product.stock - locked
        print(f"  [INVENTORY] Stock check — available: {available}, requested: {quantity}")
        return available >= quantity

    def lock_stock(self, product_id: str, quantity: int) -> bool:
        """
        Temporarily reserve (lock) the requested stock quantity.
        Prevents another concurrent transaction from taking the same items.
        This is critical for preventing overselling during flash sales.
        """
        product = self._proxy.find_by_id(product_id)
        if not product:
            return False

        locked = self._locks.get(product_id, 0)
        available = product.stock - locked

        if available < quantity:
            print(f"  [INVENTORY] Lock FAILED — insufficient stock after lock check.")
            return False

        self._locks[product_id] = locked + quantity
        print(f"  [INVENTORY] Stock LOCKED: {quantity} unit(s) of '{product.name}'")
        return True

    def unlock_stock(self, product_id: str, quantity: int) -> None:
        """
        Release a previously placed lock (e.g., on payment failure).
        """
        locked = self._locks.get(product_id, 0)
        self._locks[product_id] = max(0, locked - quantity)
        print(f"  [INVENTORY] Stock UNLOCKED: {quantity} unit(s) of '{product_id}'")

    def reduce_stock(self, product_id: str, quantity: int) -> bool:
        """
        Permanently deduct stock after a successful payment.
        Also removes the lock since the transaction is now complete.
        """
        product = self._proxy.find_by_id(product_id)
        if not product:
            return False

        new_stock = product.stock - quantity
        if new_stock < 0:
            print("  [INVENTORY] ERROR: Stock would go below zero!")
            return False

        # Update via proxy (proxy will also invalidate cache)
        success = self._proxy.update_stock(product_id, new_stock)

        if success:
            # Release the lock
            locked = self._locks.get(product_id, 0)
            self._locks[product_id] = max(0, locked - quantity)
            print(
                f"  [INVENTORY] Stock REDUCED — '{product.name}': "
                f"{product.stock + quantity} → {new_stock}"
            )

        return success
