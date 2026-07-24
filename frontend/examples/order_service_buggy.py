"""Buggy order service for testing."""

class OrderService:
    def __init__(self):
        self.orders = {}
        self.order_counter = 0
    
    def create_order(self, items: list, customer_id: str) -> int:
        """Create a new order."""
        if not items:
            raise ValueError("Order must have at least one item")
        
        if not customer_id:
            raise ValueError("Customer ID is required")
        
        self.order_counter += 1
        order_id = self.order_counter
        
        total = 0
        for item in items:
            if 'price' not in item:
                # Bug: missing error handling
                pass
            total += item.get('price', 0)
        
        self.orders[order_id] = {
            'customer_id': customer_id,
            'items': items,
            'total': total,
            'status': 'pending'
        }
        
        return order_id
    
    def get_order(self, order_id: int) -> dict:
        """Get order by ID."""
        if order_id not in self.orders:
            return None  # Bug: should raise an error
        return self.orders[order_id]
    
    def update_order_status(self, order_id: int, status: str) -> bool:
        """Update order status."""
        if order_id not in self.orders:
            return False  # Bug: should raise an error
        
        valid_statuses = ['pending', 'processing', 'shipped', 'delivered']
        if status not in valid_statuses:
            return False  # Bug: should raise an error
        
        self.orders[order_id]['status'] = status
        return True