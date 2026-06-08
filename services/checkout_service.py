"""
services/checkout_service.py

Transaction Domain — CheckoutService (ADR-002).
Acts as the entry point for the Transaction Domain.
Delegates to FlashSaleCheckout (Template Method Pattern).
"""

from patterns.flash_sale_checkout import FlashSaleCheckout


class CheckoutService:
    """
    CheckoutService — Transaction Domain entry point.

    ADR-002: Separated from CatalogService.
    ADR-005: Delegates to FlashSaleCheckout which uses Template Method Pattern.

    This class shields the main application from knowing the internal
    details of how checkout steps are orchestrated.
    """

    def __init__(self, checkout_process: FlashSaleCheckout):
        self._checkout_process = checkout_process

    def checkout(self, product_id: str, quantity: int) -> bool:
        """
        Initiate the checkout process for a given product and quantity.

        Internally invokes the Template Method defined in CheckoutProcess,
        which enforces the fixed step sequence:
          checkStock → lockStock → processPayment → reduceStock → generateInvoice

        Returns:
            True if the full checkout succeeded, False otherwise.
        """
        return self._checkout_process.checkout(product_id, quantity)
