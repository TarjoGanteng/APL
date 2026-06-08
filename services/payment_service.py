"""
services/payment_service.py

Transaction Domain Service.
Simulates payment processing with random success/failure outcomes.
"""

import random
import time


class PaymentService:
    """
    Simulates a payment gateway integration.

    In a real system this would call an external payment API.
    Here we simulate it with a random success/failure outcome
    to demonstrate the Template Method Pattern's error handling.
    """

    # Configurable success rate (70% success by default)
    SUCCESS_RATE: float = 0.70

    def process(self, product_name: str, quantity: int, total_price: float) -> bool:
        """
        Simulate payment processing.

        Args:
            product_name: Name of the purchased product.
            quantity: Number of items purchased.
            total_price: Total amount to be charged.

        Returns:
            True if payment succeeded, False otherwise.
        """
        print(f"  [PAYMENT] Processing payment of Rp {total_price:,.0f}...")
        print("  [PAYMENT] Connecting to payment gateway...", end="", flush=True)

        # Simulate network latency
        time.sleep(0.5)
        print(" done.")

        # Simulate random payment result
        success = random.random() < self.SUCCESS_RATE

        if success:
            print(f"  [PAYMENT] ✅ Payment APPROVED — Rp {total_price:,.0f}")
        else:
            print(f"  [PAYMENT] ❌ Payment DECLINED — insufficient funds or gateway error.")

        return success
