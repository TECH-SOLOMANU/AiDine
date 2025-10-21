"""
AI Dining Virtual Menu System - Utility Functions
Helper functions for logging orders, managing state, and other utilities
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

class MenuState:
    """Manages the current state of the menu system"""
    
    def __init__(self):
        self.current_item_index = 0
        self.selected_items = []
        self.menu_items = [
            {"name": "Pizza", "price": 12.99, "description": "Delicious cheese pizza"},
            {"name": "Burger", "price": 9.99, "description": "Juicy beef burger with fries"},
            {"name": "Pasta", "price": 11.99, "description": "Creamy alfredo pasta"},
            {"name": "Drinks", "price": 3.99, "description": "Soft drinks and beverages"},
            {"name": "Exit", "price": 0.00, "description": "Exit the menu system"}
        ]
        self.total_cost = 0.0
        self.order_confirmed = False
        
    def get_current_item(self) -> Dict[str, Any]:
        """Get the currently highlighted menu item"""
        return self.menu_items[self.current_item_index]
    
    def move_next(self):
        """Move to the next menu item (circular navigation)"""
        self.current_item_index = (self.current_item_index + 1) % len(self.menu_items)
        
    def move_previous(self):
        """Move to the previous menu item (circular navigation)"""
        self.current_item_index = (self.current_item_index - 1) % len(self.menu_items)
        
    def select_current_item(self):
        """Add current item to selected items (except Exit)"""
        current_item = self.get_current_item()
        if current_item["name"] != "Exit":
            self.selected_items.append(current_item.copy())
            self.total_cost += current_item["price"]
            log_action(f"Selected: {current_item['name']} - ${current_item['price']:.2f}")
        else:
            log_action("Exit selected")
            
    def confirm_order(self):
        """Confirm the current order"""
        if self.selected_items:
            self.order_confirmed = True
            save_order(self.selected_items, self.total_cost)
            log_action(f"Order confirmed! Total: ${self.total_cost:.2f}")
        else:
            log_action("No items selected to confirm")
            
    def cancel_selection(self):
        """Remove the last selected item"""
        if self.selected_items:
            removed_item = self.selected_items.pop()
            self.total_cost -= removed_item["price"]
            log_action(f"Cancelled: {removed_item['name']}")
        else:
            log_action("No items to cancel")
            
    def reset_menu(self):
        """Reset the menu to initial state"""
        self.current_item_index = 0
        self.selected_items = []
        self.total_cost = 0.0
        self.order_confirmed = False
        log_action("Menu reset")

def log_action(message: str):
    """Log actions with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    print(log_message)
    
    # Also save to log file
    log_file = "aidine_log.txt"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_message + "\n")

def save_order(selected_items: List[Dict], total_cost: float):
    """Save the order to a JSON file"""
    order_data = {
        "timestamp": datetime.now().isoformat(),
        "items": selected_items,
        "total_cost": total_cost,
        "status": "confirmed"
    }
    
    # Create orders directory if it doesn't exist
    os.makedirs("orders", exist_ok=True)
    
    # Generate unique filename
    filename = f"orders/order_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(order_data, f, indent=2)
    
    log_action(f"Order saved to {filename}")
    return filename

def load_order_history() -> List[Dict]:
    """Load all previous orders"""
    orders = []
    if os.path.exists("orders"):
        for filename in os.listdir("orders"):
            if filename.endswith(".json"):
                try:
                    with open(f"orders/{filename}", "r", encoding="utf-8") as f:
                        order = json.load(f)
                        orders.append(order)
                except Exception as e:
                    log_action(f"Error loading {filename}: {e}")
    
    # Sort by timestamp
    orders.sort(key=lambda x: x.get("timestamp", ""))
    return orders

def get_order_statistics() -> Dict[str, Any]:
    """Get statistics about orders"""
    orders = load_order_history()
    
    if not orders:
        return {"total_orders": 0, "total_revenue": 0.0, "popular_items": {}}
    
    total_revenue = sum(order.get("total_cost", 0) for order in orders)
    item_counts = {}
    
    for order in orders:
        for item in order.get("items", []):
            item_name = item.get("name", "Unknown")
            item_counts[item_name] = item_counts.get(item_name, 0) + 1
    
    # Sort items by popularity
    popular_items = dict(sorted(item_counts.items(), key=lambda x: x[1], reverse=True))
    
    return {
        "total_orders": len(orders),
        "total_revenue": total_revenue,
        "popular_items": popular_items,
        "average_order_value": total_revenue / len(orders) if orders else 0
    }

def create_gesture_mapping() -> Dict[str, str]:
    """Create the gesture to action mapping"""
    return {
        "Fist": "select",
        "Open_Palm": "cancel",
        "Pointing_Right": "next",
        "Pointing_Left": "previous", 
        "Peace": "confirm"
    }

def format_currency(amount: float) -> str:
    """Format currency with proper symbol"""
    return f"${amount:.2f}"

def create_sample_data():
    """Create some sample order data for testing"""
    sample_orders = [
        {
            "timestamp": "2025-08-28T10:30:00",
            "items": [
                {"name": "Pizza", "price": 12.99, "description": "Delicious cheese pizza"},
                {"name": "Drinks", "price": 3.99, "description": "Soft drinks and beverages"}
            ],
            "total_cost": 16.98,
            "status": "confirmed"
        },
        {
            "timestamp": "2025-08-28T11:15:00", 
            "items": [
                {"name": "Burger", "price": 9.99, "description": "Juicy beef burger with fries"}
            ],
            "total_cost": 9.99,
            "status": "confirmed"
        }
    ]
    
    os.makedirs("orders", exist_ok=True)
    for i, order in enumerate(sample_orders):
        filename = f"orders/sample_order_{i+1}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(order, f, indent=2)
    
    log_action("Sample data created")

if __name__ == "__main__":
    # Test the utility functions
    print("Testing AI Dining Utilities...")
    
    # Create sample data
    create_sample_data()
    
    # Test menu state
    menu = MenuState()
    print(f"Current item: {menu.get_current_item()['name']}")
    
    menu.move_next()
    print(f"Next item: {menu.get_current_item()['name']}")
    
    menu.select_current_item()
    print(f"Selected items: {len(menu.selected_items)}")
    print(f"Total cost: {format_currency(menu.total_cost)}")
    
    # Test statistics
    stats = get_order_statistics()
    print(f"Order statistics: {stats}")
