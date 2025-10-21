"""
Pepper's Ghost Hologram Setup for AI Dining Menu
Creates true floating hologram effect using 45-degree glass illusion
"""

import cv2
import numpy as np
from menu_ui import OpenCVMenuUI

class PeppersGhostMenu(OpenCVMenuUI):
    """Optimized menu for Pepper's Ghost hologram display"""
    
    def __init__(self):
        super().__init__("Hologram Menu")
        self.hologram_mode = True
        
    def create_hologram_background(self):
        """Create black background optimized for hologram projection"""
        # Pure black background for invisible projection areas
        img = np.zeros((self.window_height, self.window_width, 3), dtype=np.uint8)
        
        # Bright, glowing title
        title = "AI DINING HOLOGRAM"
        title_size = cv2.getTextSize(title, self.font, 2.0, 4)[0]
        title_x = (self.window_width - title_size[0]) // 2
        
        # Add glow effect
        for offset in range(5, 0, -1):
            color_intensity = 255 - (offset * 30)
            cv2.putText(img, title, (title_x, 80), self.font, 2.0, 
                       (0, color_intensity, 255), offset*2)
        
        # Bright core text
        cv2.putText(img, title, (title_x, 80), self.font, 2.0, (0, 255, 255), 4)
        
        return img
    
    def draw_hologram_menu_items(self, img):
        """Draw menu items with hologram-optimized styling"""
        y_offset = 150
        
        for i, item in enumerate(self.menu_state.menu_items):
            is_current = (i == self.menu_state.current_item_index)
            
            if is_current:
                # Bright, glowing selection
                glow_color = (0, 255, 255)  # Cyan
                text_color = (255, 255, 255)  # White
                
                # Glow effect
                for offset in range(3, 0, -1):
                    alpha = 255 - (offset * 60)
                    cv2.rectangle(img, (50-offset*2, y_offset-20-offset*2), 
                                 (self.window_width-50+offset*2, y_offset+60+offset*2), 
                                 (0, alpha, alpha), 2)
                
                # Main selection box
                cv2.rectangle(img, (50, y_offset-20), (self.window_width-50, y_offset+60), 
                             glow_color, 3)
            else:
                text_color = (150, 150, 255)  # Dim blue
            
            # Item text with glow
            emoji_dict = {"Pizza": "🍕", "Burger": "🍔", "Pasta": "🍝", "Drinks": "🥤", "Exit": "🚪"}
            emoji = emoji_dict.get(item["name"], "🍽️")
            
            main_text = f"{emoji} {item['name']} - ${item['price']:.2f}"
            
            if is_current:
                # Add glow to selected text
                cv2.putText(img, main_text, (70, y_offset+10), self.font, 1.2, (0, 200, 255), 4)
            
            cv2.putText(img, main_text, (70, y_offset+10), self.font, 1.2, text_color, 2)
            
            y_offset += 90
    
    def run_hologram_display(self):
        """Run hologram-optimized display"""
        cv2.namedWindow(self.window_name, cv2.WINDOW_FULLSCREEN)
        
        print("🌟 HOLOGRAM MODE ACTIVE")
        print("Setup Instructions:")
        print("1. Connect monitor to projector")
        print("2. Position 45-degree glass sheet")
        print("3. Darken room lighting")
        print("4. Enjoy floating hologram!")
        
        while True:
            img = self.create_hologram_background()
            self.draw_hologram_menu_items(img)
            
            # Add floating particles effect
            self.add_particle_effects(img)
            
            cv2.imshow(self.window_name, img)
            
            key = cv2.waitKey(30) & 0xFF
            if key == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def add_particle_effects(self, img):
        """Add floating particle effects for more hologram feel"""
        import random
        import time
        
        # Create moving particles
        current_time = int(time.time() * 2)  # Slow animation
        
        for i in range(20):
            # Random floating particles
            x = (current_time * 3 + i * 50) % self.window_width
            y = 200 + int(30 * np.sin((current_time + i) * 0.1))
            
            # Particle with fade effect
            alpha = int(128 + 127 * np.sin((current_time + i) * 0.2))
            cv2.circle(img, (x, y), 3, (0, alpha, 255), -1)

if __name__ == "__main__":
    hologram = PeppersGhostMenu()
    hologram.run_hologram_display()
