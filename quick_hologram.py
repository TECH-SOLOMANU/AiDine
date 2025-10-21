"""
QUICK HOLOGRAM DEMO - 5 MINUTE SETUP
For immediate "floating in air" presentation
"""

import cv2
import numpy as np

def create_smartphone_hologram_pyramid():
    """Instructions for smartphone hologram pyramid"""
    instructions = """
    📱 SMARTPHONE HOLOGRAM PYRAMID (5 MIN SETUP)
    
    MATERIALS:
    • Smartphone or tablet
    • 4 pieces of clear plastic (old CD cases work)
    • Tape
    • Dark room
    
    STEPS:
    1. Cut 4 identical trapezoid shapes from clear plastic
    2. Tape together to form pyramid shape
    3. Place pyramid on smartphone screen
    4. Run hologram content on phone
    5. Menu appears floating above pyramid!
    
    SIZE GUIDE:
    • Small pyramid: 3" base, 1" top, 2" height
    • Large pyramid: 6" base, 2" top, 4" height
    """
    return instructions

def create_tablet_hologram_effect():
    """Create hologram effect optimized for tablet display"""
    # Create black background with 4 copies of menu in each corner
    width, height = 1920, 1080
    img = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Menu content for each quadrant
    menu_text = [
        "🍕 PIZZA - $12.99",
        "🍔 BURGER - $9.99", 
        "🍝 PASTA - $11.99",
        "🥤 DRINKS - $3.99"
    ]
    
    # Draw menu in 4 orientations (for pyramid reflection)
    positions = [
        (width//4, height//4),      # Top-left
        (3*width//4, height//4),    # Top-right  
        (width//4, 3*height//4),    # Bottom-left
        (3*width//4, 3*height//4)   # Bottom-right
    ]
    
    rotations = [0, 90, 180, 270]  # Degrees for each quadrant
    
    for i, (pos, rotation) in enumerate(zip(positions, rotations)):
        # Create rotated text for each quadrant
        for j, text in enumerate(menu_text):
            y_offset = pos[1] + (j * 40) - 80
            cv2.putText(img, text, (pos[0]-100, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    
    return img

def run_pyramid_hologram():
    """Run hologram display optimized for pyramid projection"""
    print("📱 SMARTPHONE PYRAMID HOLOGRAM")
    print("=" * 40)
    print(create_smartphone_hologram_pyramid())
    print("\n🚀 Starting hologram display...")
    print("Place pyramid on screen when ready!")
    
    cv2.namedWindow('Pyramid Hologram', cv2.WINDOW_FULLSCREEN)
    
    while True:
        # Create pyramid-optimized display
        hologram_frame = create_tablet_hologram_effect()
        
        # Add animated elements
        import time
        current_time = time.time()
        
        # Pulsing glow effect
        glow_intensity = int(128 + 127 * np.sin(current_time * 2))
        
        # Add center title
        cv2.putText(hologram_frame, "AI DINING MENU", 
                   (800, 540), cv2.FONT_HERSHEY_SIMPLEX, 2, 
                   (0, glow_intensity, 255), 4)
        
        cv2.imshow('Pyramid Hologram', hologram_frame)
        
        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            break
    
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_pyramid_hologram()
