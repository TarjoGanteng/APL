"""
patterns/flash_sale_checkout.py

=======================================================================
DESIGN PATTERN: TEMPLATE METHOD PATTERN — Concrete Implementation
=======================================================================

FlashSaleCheckout adalah concrete subclass dari CheckoutProcess.

Mengimplementasikan semua abstract step yang didefinisikan oleh
template method `checkout()` di CheckoutProcess:

  - checkStock()       → delegasi ke InventoryService
  - lockStock()        → delegasi ke InventoryService
  - processPayment()   → delegasi ke PaymentService
  - rollbackLock()     → delegasi ke InventoryService (unlock)
  - reduceStock()      → delegasi ke InventoryService
  - generateInvoice()  → delegasi ke InvoiceService

Urutan langkah TIDAK bisa diubah — sudah dikunci di template method.
=======================================================================
"""

from entities.product import Product
from repository.product_repository_proxy import ProductRepositoryProxy
from services.inventory_service import InventoryService
from services.payment_service import PaymentService
from services.invoice_service import InvoiceService
from patterns.checkout_process import CheckoutProcess


class FlashSaleCheckout(CheckoutProcess):
    """
    === TEMPLATE METHOD PATTERN — Concrete Class ===

    Implements the checkout steps specifically for Flash Sale events.
    Depends on InventoryService, PaymentService, and InvoiceService.
    """

    def __init__(
        self,
        proxy: ProductRepositoryProxy,
        inventory_service: InventoryService,
        payment_service: PaymentService,
        invoice_service: InvoiceService,
    ):
        self._proxy = proxy
        self._inventory = inventory_service
        self._payment = payment_service
        self._invoice_svc = invoice_service

    # ---------------------------------------------------------------
    # Helper: resolve product (needed by multiple steps)
    # ---------------------------------------------------------------

    def _get_product(self, product_id: str) -> Product | None:
        return self._proxy.find_by_id(product_id)

    # ---------------------------------------------------------------
    # Concrete implementations of abstract steps
    # ---------------------------------------------------------------

    def checkStock(self, product_id: str, quantity: int) -> bool:
        """Step 1 implementation: delegate to InventoryService."""
        return self._inventory.check_stock(product_id, quantity)

    def lockStock(self, product_id: str, quantity: int) -> bool:
        """Step 2 implementation: delegate to InventoryService."""
        return self._inventory.lock_stock(product_id, quantity)

    def processPayment(self, product_id: str, quantity: int) -> bool:
        """Step 3 implementation: delegate to PaymentService."""
        product = self._get_product(product_id)
        if not product:
            return False
        total = product.price * quantity
        return self._payment.process(product.name, quantity, total)

    def rollbackLock(self, product_id: str, quantity: int) -> None:
        """Rollback implementation: release the stock lock."""
        self._inventory.unlock_stock(product_id, quantity)

    def reduceStock(self, product_id: str, quantity: int) -> bool:
        """Step 4 implementation: delegate to InventoryService."""
        return self._inventory.reduce_stock(product_id, quantity)

    def generateInvoice(self, product_id: str, quantity: int) -> None:
        """Step 5 implementation: generate and display invoice."""
        product = self._get_product(product_id)
        if not product:
            return
        total = product.price * quantity
        invoice = self._invoice_svc.generate(product.name, quantity, total)
        self._invoice_svc.display(invoice)
