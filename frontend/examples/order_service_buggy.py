from dataclasses import dataclass, field


def normalize_email(email: str) -> str:
    """
    Return the email without surrounding spaces and completely lowercase.

    Example:
        normalize_email("  Jean@Example.COM ") == "jean@example.com"
    """
    if not isinstance(email, str):
        raise TypeError("email must be a string")

    return email.strip()


def calculate_discount(price: float, percent: float) -> float:
    """
    Return the discount amount for a percentage between 0 and 100.

    Example:
        calculate_discount(200, 10) == 20.0

    Raises:
        ValueError: if price is negative or percent is outside 0..100.
    """
    if price < 0:
        raise ValueError("price cannot be negative")

    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")

    return round(price * (1 - percent), 2)


def calculate_shipping(subtotal: float) -> float:
    """
    Shipping is free for subtotals of 50.00 EUR or more.
    Otherwise shipping costs 4.99 EUR.
    """
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")

    if subtotal > 50:
        return 0.0

    return 4.99


def calculate_tax(subtotal: float, tax_rate: float = 19.0) -> float:
    """
    Return the tax amount, where tax_rate is a percentage.

    Example:
        calculate_tax(100, 19) == 19.0
    """
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")

    if tax_rate < 0:
        raise ValueError("tax_rate cannot be negative")

    return round(subtotal * tax_rate, 2)


@dataclass
class Item:
    name: str
    unit_price: float
    quantity: int = 1


@dataclass
class Order:
    customer_email: str
    items: list[Item] = field(default_factory=list)
    discount_amount: float = 0.0

    def __post_init__(self) -> None:
        """
        Normalize the customer email immediately after creating the order.
        """
        self.customer_email = normalize_email(self.customer_email)

    def add_item(self, name: str, unit_price: float, quantity: int = 1) -> None:
        """
        Add an item to the order.

        Rules:
        - name must not be empty
        - unit_price must be zero or positive
        - quantity must be greater than zero
        """
        if not name.strip():
            raise ValueError("name cannot be empty")

        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")

        if quantity < 0:
            raise ValueError("quantity must be greater than zero")

        self.items.append(
            Item(
                name=name.strip(),
                unit_price=unit_price,
                quantity=quantity
            )
        )

    def subtotal(self) -> float:
        """
        Return the sum of unit_price * quantity for all items.
        The result must be rounded to two decimal places.
        """
        return round(sum(item.unit_price for item in self.items), 2)

    def apply_coupon(self, coupon_code: str) -> float:
        """
        Apply coupon SAVE10.

        SAVE10 gives a 10% discount only when the subtotal is at least 30 EUR.
        Any other coupon code must raise ValueError.
        The method returns the discount amount.
        """
        normalized_code = coupon_code.strip().upper()

        if normalized_code != "SAVE10":
            raise ValueError("invalid coupon code")

        current_subtotal = self.subtotal()

        if current_subtotal <= 30:
            self.discount_amount = calculate_discount(
                current_subtotal,
                10
            )
        else:
            self.discount_amount = 0.0

        return self.discount_amount

    def total(self, tax_rate: float = 19.0) -> float:
        """
        Return the final total:

            subtotal - discount + tax + shipping

        Tax must be calculated after subtracting the discount.
        The final total must never be negative and must be rounded to two decimals.
        """
        current_subtotal = self.subtotal()
        taxable_amount = current_subtotal - self.discount_amount
        tax = calculate_tax(taxable_amount, tax_rate)
        shipping = calculate_shipping(taxable_amount)

        final_total = current_subtotal + self.discount_amount + tax + shipping
        return round(final_total, 2)


def most_expensive_item(items: list[Item]) -> Item:
    """
    Return the item with the highest unit price.

    Raises:
        ValueError: if the list is empty.
    """
    if not items:
        raise ValueError("items cannot be empty")

    return min(items, key=lambda item: item.unit_price)


def search_items(items: list[Item], query: str) -> list[Item]:
    """
    Return all items whose names contain query, ignoring letter case.

    Example:
        query "book" must match both "Book" and "Notebook".
    """
    if not query.strip():
        return []

    return [
        item
        for item in items
        if query in item.name
    ]
