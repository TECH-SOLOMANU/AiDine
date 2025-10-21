"""
AI Dining Virtual Menu System - AR Version
Creates augmented reality overlay effect to make menu appear "floating"
"""

import cv2
import numpy as np
from menu_ui import OpenCVMenuUI
from utils import MenuState, format_currency

class ARMenuUI(OpenCVMenuUI):
    """AR version that overlays menu on camera feed"""
    
    def __init__(self):
        super().__init__("AI Dining AR Menu")
        self.ar_mode = True
        self.menu_opacity = 0.8
        self.background_blur = True
        
    def create_ar_overlay(self, camera_frame, menu_elements):
        """Create AR overlay effect"""
        if camera_frame is None:
            return self.create_menu_background()
        
        # Create semi-transparent overlay
        overlay = camera_frame.copy()
        
        # Add blur effect to background
        if self.background_blur:
            overlay = cv2.GaussianBlur(overlay, (15, 15), 0)
        
        # Create menu panel with transparency
        menu_panel = np.zeros_like(overlay)
        self.draw_menu_items(menu_panel)
        self.draw_order_summary(menu_panel)
        
        # Blend menu with camera feed
        result = cv2.addWeighted(overlay, 1-self.menu_opacity, menu_panel, self.menu_opacity, 0)
        
        # Add gesture instructions as floating text
        cv2.putText(result, "🤚 USE GESTURES TO CONTROL", 
                   (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
        
        return result
    
    def run(self):
        """AR Menu loop"""
        cap = cv2.VideoCapture(0)
        self.start_camera()
        
        while True:
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                # Process gestures
                annotated_frame, gesture, confidence = self.gesture_controller.gesture_recognizer.process_frame(frame)
                
                # Create AR overlay
                ar_frame = self.create_ar_overlay(annotated_frame, None)
                
                # Show AR view
                cv2.imshow(self.window_name, ar_frame)
                
                # Handle input
                key = cv2.waitKey(30) & 0xFF
                if key == ord('q'):
                    break
        
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    ar_menu = ARMenuUI()
    ar_menu.run()
