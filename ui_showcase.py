"""
🎨 BEAUTIFUL UI SHOWCASE
Compare regular vs beautiful menu implementations
"""

import cv2
import numpy as np
import time
from threading import Thread

def create_comparison_demo():
    """Create a comparison demo showing both menu styles"""
    
    # Demo images
    demo_width = 1600
    demo_height = 900
    
    # Create comparison frame
    comparison_frame = np.zeros((demo_height, demo_width, 3), dtype=np.uint8)
    
    # Split screen setup
    left_side = comparison_frame[:, :demo_width//2]
    right_side = comparison_frame[:, demo_width//2:]
    
    # Colors
    colors = {
        'background': (25, 25, 35),
        'primary': (64, 224, 208),
        'secondary': (255, 165, 0),
        'text': (255, 255, 255),
        'success': (0, 255, 127)
    }
    
    # Left side - Regular Menu mockup
    left_side[:] = (45, 45, 45)  # Dark gray background
    cv2.putText(left_side, "REGULAR MENU", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    cv2.putText(left_side, "• Basic OpenCV interface", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    cv2.putText(left_side, "• Simple rectangles", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    cv2.putText(left_side, "• Static colors", (50, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    cv2.putText(left_side, "• Basic layout", (50, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    
    # Simple menu items mockup
    for i in range(4):
        y = 250 + i * 80
        cv2.rectangle(left_side, (40, y), (700, y + 60), (70, 70, 70), -1)
        cv2.rectangle(left_side, (40, y), (700, y + 60), (100, 100, 100), 2)
        cv2.putText(left_side, f"Item {i+1}", (60, y + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Right side - Beautiful Menu mockup
    # Create gradient background
    for y in range(demo_height):
        for x in range(demo_width//2):
            factor = (x + y) / (demo_width//2 + demo_height)
            b = int(colors['background'][0] * (1 - factor) + (45, 50, 65)[0] * factor)
            g = int(colors['background'][1] * (1 - factor) + (45, 50, 65)[1] * factor)
            r = int(colors['background'][2] * (1 - factor) + (45, 50, 65)[2] * factor)
            right_side[y, x] = [b, g, r]
    
    # Header gradient
    for x in range(demo_width//2):
        factor = x / (demo_width//2)
        b = int(colors['primary'][0] * (1 - factor) + colors['secondary'][0] * factor)
        g = int(colors['primary'][1] * (1 - factor) + colors['secondary'][1] * factor)
        r = int(colors['primary'][2] * (1 - factor) + colors['secondary'][2] * factor)
        right_side[0:120, x] = [b, g, r]
    
    # Title with glow effect
    title = "BEAUTIFUL MENU ✨"
    for offset in range(5, 0, -1):
        cv2.putText(right_side, title, (50 - offset, 50 + offset), cv2.FONT_HERSHEY_COMPLEX, 1.5, 
                   (int(colors['primary'][0] * 0.3), int(colors['primary'][1] * 0.3), int(colors['primary'][2] * 0.3)), 3)
    cv2.putText(right_side, title, (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1.5, colors['text'], 3)
    
    # Features list
    features = [
        "• Gradient backgrounds",
        "• Rounded corners", 
        "• Glowing effects",
        "• Animations",
        "• Modern typography",
        "• Beautiful icons"
    ]
    
    for i, feature in enumerate(features):
        cv2.putText(right_side, feature, (50, 140 + i * 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colors['primary'], 2)
    
    # Beautiful menu items mockup with rounded corners
    def draw_rounded_rect(img, pt1, pt2, color, thickness=-1, radius=15):
        x1, y1 = pt1
        x2, y2 = pt2
        
        if thickness == -1:
            cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
            cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)
    
    menu_items = ["🍕 Artisan Pizza", "🍔 Gourmet Burger", "🍝 Fresh Pasta", "🥤 Craft Drinks"]
    
    for i, item in enumerate(menu_items):
        y = 320 + i * 90
        
        # Card background with glow effect for selected item
        if i == 1:  # Simulate selected item
            # Glow effect
            for offset in range(8, 0, -1):
                glow_color = tuple(int(c * 0.2 * offset / 8) for c in colors['success'])
                draw_rounded_rect(right_side, (40 - offset, y - offset), (650 + offset, y + 70 + offset), glow_color, -1, 15 + offset)
            
            # Main card
            draw_rounded_rect(right_side, (40, y), (650, y + 70), colors['success'], -1, 15)
            text_color = (0, 0, 0)
        else:
            draw_rounded_rect(right_side, (40, y), (650, y + 70), (45, 50, 65), -1, 15)
            draw_rounded_rect(right_side, (40, y), (650, y + 70), colors['primary'], 2, 15)
            text_color = colors['text']
        
        # Item text
        cv2.putText(right_side, item, (60, y + 45), cv2.FONT_HERSHEY_SIMPLEX, 0.8, text_color, 2)
        
        # Price
        cv2.putText(right_side, "$12.99", (550, y + 45), cv2.FONT_HERSHEY_SIMPLEX, 0.8, colors['secondary'], 2)
    
    return comparison_frame

def show_ui_features():
    """Display UI enhancement features"""
    
    features_frame = np.full((800, 1200, 3), (25, 25, 35), dtype=np.uint8)
    
    # Title
    title = "🎨 BEAUTIFUL UI FEATURES"
    cv2.putText(features_frame, title, (200, 80), cv2.FONT_HERSHEY_COMPLEX, 1.8, (64, 224, 208), 4)
    
    # Feature categories
    categories = [
        {
            "title": "🌈 VISUAL ENHANCEMENTS",
            "items": [
                "• Gradient backgrounds with noise patterns",
                "• Rounded corner cards with shadows",
                "• Glowing text effects",
                "• Animated pulsing selections",
                "• Modern color palette (Turquoise/Orange/Violet)",
                "• Professional typography"
            ],
            "x": 50,
            "y": 150
        },
        {
            "title": "✨ INTERACTIVE EFFECTS", 
            "items": [
                "• Real-time animations",
                "• Pulsing selected items",
                "• Smooth gradient transitions",
                "• Dynamic status indicators", 
                "• Live camera feed with rounded corners",
                "• Floating order confirmation"
            ],
            "x": 650,
            "y": 150
        },
        {
            "title": "🚀 ENHANCED FUNCTIONALITY",
            "items": [
                "• Beautiful gesture instruction panel",
                "• Enhanced order summary with badges",
                "• Status bar with keyboard shortcuts",
                "• Professional camera feed display",
                "• Animated header with live time",
                "• Smooth navigation effects"
            ],
            "x": 50,
            "y": 450
        },
        {
            "title": "🎯 USER EXPERIENCE",
            "items": [
                "• Intuitive card-based layout",
                "• Clear visual hierarchy",
                "• Responsive design elements",
                "• Accessibility-friendly colors",
                "• Professional presentation ready",
                "• Smooth 30fps rendering"
            ],
            "x": 650,
            "y": 450
        }
    ]
    
    colors = {
        'primary': (64, 224, 208),
        'secondary': (255, 165, 0), 
        'text': (255, 255, 255),
        'text_secondary': (200, 200, 200)
    }
    
    for category in categories:
        # Category title
        cv2.putText(features_frame, category["title"], (category["x"], category["y"]), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, colors['secondary'], 2)
        
        # Category items
        for i, item in enumerate(category["items"]):
            item_y = category["y"] + 40 + i * 35
            cv2.putText(features_frame, item, (category["x"], item_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, colors['text_secondary'], 1)
    
    return features_frame

def main():
    """Run the beautiful UI showcase"""
    print("🎨 BEAUTIFUL UI SHOWCASE")
    print("=" * 40)
    print("Comparing Regular vs Beautiful Menu implementations")
    print("Press any key to continue through the demo...")
    
    # Show comparison
    comparison = create_comparison_demo()
    cv2.imshow("Regular vs Beautiful Menu Comparison", comparison)
    cv2.waitKey(0)
    
    # Show features
    features = show_ui_features()
    cv2.imshow("Beautiful UI Features", features)
    cv2.waitKey(0)
    
    # Instructions
    instructions = np.full((600, 1000, 3), (25, 25, 35), dtype=np.uint8)
    
    cv2.putText(instructions, "🚀 HOW TO USE THE BEAUTIFUL MENU", (150, 80), 
               cv2.FONT_HERSHEY_COMPLEX, 1.4, (64, 224, 208), 3)
    
    steps = [
        "1. Run: py beautiful_menu.py",
        "2. Press SPACE to activate camera and gestures",
        "3. Use hand gestures to navigate:",
        "   👊 Fist = Select item",
        "   👉 Point Right = Next item",
        "   👈 Point Left = Previous item", 
        "   ✋ Open Palm = Cancel selection",
        "   ✌️ Peace Sign = Confirm order",
        "4. Enjoy the beautiful animations!",
        "",
        "💡 Pro tip: Good lighting improves gesture detection",
        "⌨️ Keyboard backup: N/P (navigate), S (select), C (cancel)"
    ]
    
    for i, step in enumerate(steps):
        y = 150 + i * 35
        color = (255, 165, 0) if step.startswith((' ', '💡', '⌨️')) else (255, 255, 255)
        size = 0.5 if step.startswith(' ') else 0.7
        cv2.putText(instructions, step, (50, y), cv2.FONT_HERSHEY_SIMPLEX, size, color, 1)
    
    cv2.imshow("How to Use Beautiful Menu", instructions)
    cv2.waitKey(0)
    
    cv2.destroyAllWindows()
    print("\n✨ Ready to use your beautiful AI dining menu!")
    print("Run: py beautiful_menu.py to start")

if __name__ == "__main__":
    main()
