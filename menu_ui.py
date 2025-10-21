"""
AI Dining Virtual Menu System - Menu UI
Floating menu interface using OpenCV
Displays menu items, handles navigation, and shows order status
"""

import cv2
import time
import threading
from typing import Optional, Tuple
import numpy as np
from utils import MenuState, log_action, format_currency, get_order_statistics
from gesture_control import GestureController

"""
AI Dining Virtual Menu System - Menu UI
Floating menu interface using OpenCV
Displays menu items, handles navigation, and shows order status
"""

import cv2
import time
import threading
from typing import Optional, Tuple
import numpy as np
from utils import MenuState, log_action, format_currency, get_order_statistics
from gesture_control import GestureController

class OpenCVMenuUI:
    """OpenCV-based floating menu interface"""
    
    def __init__(self, window_name="AI Dining Menu"):
        self.window_name = window_name
        self.menu_state = MenuState()
        self.gesture_controller = GestureController(self.menu_state)
        
        # UI settings
        self.window_width = 1200
        self.window_height = 800
        self.background_color = (45, 45, 45)  # Dark gray
        self.highlight_color = (0, 255, 127)  # Spring green
        self.text_color = (255, 255, 255)     # White
        self.accent_color = (255, 165, 0)     # Orange
        
        # Camera settings
        self.camera_active = False
        self.cap = None
        self.gesture_thread = None
        self.stop_gesture_thread = False
        
        # Fonts
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.8
        self.font_thickness = 2
        
        # Layout settings
        self.menu_start_y = 150
        self.item_height = 80
        self.item_spacing = 20
        self.sidebar_width = 400
        
        log_action("OpenCV Menu UI initialized")
        
    def create_menu_background(self) -> np.ndarray:
        """Create the main menu background"""
        # Create blank image
        img = np.full((self.window_height, self.window_width, 3), self.background_color, dtype=np.uint8)
        
        # Add title
        title = "AI Dining Virtual Menu"
        title_size = cv2.getTextSize(title, self.font, 1.5, 3)[0]
        title_x = (self.window_width - title_size[0]) // 2
        cv2.putText(img, title, (title_x, 50), self.font, 1.5, self.accent_color, 3)
        
        # Add subtitle with current time
        current_time = time.strftime("%H:%M:%S")
        subtitle = f"Current Time: {current_time}"
        subtitle_size = cv2.getTextSize(subtitle, self.font, 0.6, 1)[0]
        subtitle_x = (self.window_width - subtitle_size[0]) // 2
        cv2.putText(img, subtitle, (subtitle_x, 80), self.font, 0.6, self.text_color, 1)
        
        # Add separator line
        cv2.line(img, (50, 100), (self.window_width - 50, 100), self.accent_color, 2)
        
        return img
    
    def draw_menu_items(self, img: np.ndarray):
        """Draw menu items on the image"""
        y_offset = self.menu_start_y
        
        # Title for menu section
        cv2.putText(img, "Menu Items:", (50, y_offset - 20), self.font, 1.0, self.text_color, 2)
        
        for i, item in enumerate(self.menu_state.menu_items):
            is_current = (i == self.menu_state.current_item_index)
            
            # Item background
            if is_current:
                cv2.rectangle(img, (40, y_offset - 10), (700, y_offset + self.item_height - 10), 
                             self.highlight_color, -1)
                cv2.rectangle(img, (40, y_offset - 10), (700, y_offset + self.item_height - 10), 
                             self.accent_color, 3)
                text_color = (0, 0, 0)  # Black text on highlighted background
            else:
                cv2.rectangle(img, (40, y_offset - 10), (700, y_offset + self.item_height - 10), 
                             (70, 70, 70), -1)
                cv2.rectangle(img, (40, y_offset - 10), (700, y_offset + self.item_height - 10), 
                             (100, 100, 100), 2)
                text_color = self.text_color
            
            # Item emoji and name
            emoji_dict = {"Pizza": "🍕", "Burger": "🍔", "Pasta": "🍝", "Drinks": "🥤", "Exit": "🚪"}
            emoji = emoji_dict.get(item["name"], "🍽️")
            
            # Main text
            main_text = f"{emoji} {item['name']} - {format_currency(item['price'])}"
            cv2.putText(img, main_text, (60, y_offset + 25), self.font, self.font_scale, text_color, self.font_thickness)
            
            # Description
            description = item['description']
            cv2.putText(img, description, (60, y_offset + 50), self.font, 0.5, text_color, 1)
            
            # Current selection indicator
            if is_current:
                cv2.putText(img, ">>> SELECTED <<<", (500, y_offset + 25), self.font, 0.7, (0, 0, 0), 2)
            
            y_offset += self.item_height + self.item_spacing
    
    def draw_order_summary(self, img: np.ndarray):
        """Draw current order summary"""
        x_start = self.window_width - self.sidebar_width + 20
        y_start = self.menu_start_y
        
        # Title
        cv2.putText(img, "Current Order:", (x_start, y_start - 20), self.font, 1.0, self.text_color, 2)
        
        # Order background
        cv2.rectangle(img, (x_start - 10, y_start - 10), 
                     (self.window_width - 20, y_start + 300), (60, 60, 60), -1)
        cv2.rectangle(img, (x_start - 10, y_start - 10), 
                     (self.window_width - 20, y_start + 300), self.accent_color, 2)
        
        y_offset = y_start + 30
        
        if self.menu_state.selected_items:
            # List selected items
            for i, item in enumerate(self.menu_state.selected_items):
                item_text = f"{i+1}. {item['name']} - {format_currency(item['price'])}"
                cv2.putText(img, item_text, (x_start, y_offset), self.font, 0.6, self.text_color, 1)
                y_offset += 25
            
            # Total
            cv2.line(img, (x_start, y_offset), (self.window_width - 40, y_offset), self.text_color, 1)
            y_offset += 20
            
            total_text = f"Total: {format_currency(self.menu_state.total_cost)}"
            cv2.putText(img, total_text, (x_start, y_offset), self.font, 0.8, self.accent_color, 2)
            
            items_text = f"Items: {len(self.menu_state.selected_items)}"
            cv2.putText(img, items_text, (x_start, y_offset + 30), self.font, 0.6, self.text_color, 1)
            
        else:
            cv2.putText(img, "No items selected", (x_start, y_offset), self.font, 0.7, self.text_color, 1)
            cv2.putText(img, "Use gestures to add items!", (x_start, y_offset + 30), self.font, 0.5, self.text_color, 1)
    
    def draw_gesture_instructions(self, img: np.ndarray):
        """Draw gesture control instructions"""
        x_start = self.window_width - self.sidebar_width + 20
        y_start = self.menu_start_y + 350
        
        # Title
        cv2.putText(img, "Gesture Controls:", (x_start, y_start), self.font, 1.0, self.text_color, 2)
        
        # Instructions background
        cv2.rectangle(img, (x_start - 10, y_start + 10), 
                     (self.window_width - 20, y_start + 200), (60, 60, 60), -1)
        cv2.rectangle(img, (x_start - 10, y_start + 10), 
                     (self.window_width - 20, y_start + 200), self.accent_color, 2)
        
        instructions = [
            "Fist: Select item",
            "Open Palm: Cancel",
            "Point Right: Next",
            "Point Left: Previous", 
            "Peace: Confirm order"
        ]
        
        y_offset = y_start + 40
        for instruction in instructions:
            cv2.putText(img, instruction, (x_start, y_offset), self.font, 0.5, self.text_color, 1)
            y_offset += 25
    
    def draw_camera_feed(self, img: np.ndarray, camera_frame: Optional[np.ndarray]):
        """Draw camera feed with gesture recognition"""
        x_start = 50
        y_start = self.window_height - 250
        feed_width = 300
        feed_height = 200
        
        # Camera feed background
        cv2.rectangle(img, (x_start - 5, y_start - 25), 
                     (x_start + feed_width + 5, y_start + feed_height + 5), 
                     self.accent_color, 2)
        
        cv2.putText(img, "Camera Feed:", (x_start, y_start - 10), self.font, 0.7, self.text_color, 2)
        
        if camera_frame is not None:
            # Resize camera frame to fit
            resized_frame = cv2.resize(camera_frame, (feed_width, feed_height))
            img[y_start:y_start + feed_height, x_start:x_start + feed_width] = resized_frame
            
            # Add gesture active indicator
            cv2.putText(img, "GESTURE RECOGNITION ACTIVE", 
                       (x_start, y_start + feed_height + 20), 
                       self.font, 0.4, (0, 255, 0), 1)
        else:
            # No camera feed - show message
            cv2.rectangle(img, (x_start, y_start), (x_start + feed_width, y_start + feed_height), 
                         (50, 50, 50), -1)
            cv2.putText(img, "Camera Off", (x_start + 80, y_start + 80), 
                       self.font, 0.8, self.text_color, 2)
            cv2.putText(img, "Press SPACE", (x_start + 70, y_start + 110), 
                       self.font, 0.6, (0, 255, 255), 2)
            cv2.putText(img, "to activate", (x_start + 80, y_start + 140), 
                       self.font, 0.6, (0, 255, 255), 2)
    
    def draw_controls_help(self, img: np.ndarray):
        """Draw keyboard controls help"""
        help_text = [
            "Keyboard Controls:",
            "SPACE: Start/Stop Camera",
            "N: Next Item",
            "P: Previous Item", 
            "S: Select Item",
            "C: Cancel Last",
            "ENTER: Confirm Order",
            "Q/ESC: Quit"
        ]
        
        x_start = 400
        y_start = self.window_height - 200
        
        for i, text in enumerate(help_text):
            color = self.accent_color if i == 0 else self.text_color
            thickness = 2 if i == 0 else 1
            cv2.putText(img, text, (x_start, y_start + i * 20), self.font, 0.5, color, thickness)
    
    def start_camera(self):
        """Start camera for gesture recognition"""
        if not self.camera_active:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                self.camera_active = True
                self.stop_gesture_thread = False
                self.gesture_thread = threading.Thread(target=self.gesture_loop)
                self.gesture_thread.start()
                log_action("Camera started for menu")
            else:
                log_action("Failed to start camera")
    
    def stop_camera(self):
        """Stop camera and gesture recognition"""
        if self.camera_active:
            self.camera_active = False
            self.stop_gesture_thread = True
            
            if self.gesture_thread and self.gesture_thread.is_alive():
                self.gesture_thread.join(timeout=2)
            
            if self.cap:
                self.cap.release()
                self.cap = None
            
            log_action("Camera stopped")
    
    def gesture_loop(self):
        """Gesture recognition loop in separate thread"""
        current_frame = None
        
        while self.camera_active and not self.stop_gesture_thread:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    frame = cv2.flip(frame, 1)
                    
                    try:
                        # Process gesture
                        result = self.gesture_controller.gesture_recognizer.process_frame(frame)
                        if result and len(result) >= 3:
                            annotated_frame, gesture, confidence = result
                            current_frame = annotated_frame
                            
                            # Process gesture for menu actions
                            if gesture != "None":
                                action_performed = self.gesture_controller.process_gesture(gesture)
                                if action_performed and self.menu_state.get_current_item()["name"] == "Exit":
                                    log_action("Exit selected via gesture")
                                    break
                        else:
                            log_action("Warning: Invalid gesture processing result")
                    except Exception as e:
                        log_action(f"Error in gesture loop: {e}")
            
            time.sleep(0.1)
    
    def get_current_camera_frame(self) -> Optional[np.ndarray]:
        """Get current camera frame for display"""
        if self.camera_active and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                try:
                    result = self.gesture_controller.gesture_recognizer.process_frame(frame)
                    if result and len(result) >= 3:
                        annotated_frame, _, _ = result
                        return annotated_frame
                    else:
                        return frame  # Return original frame if processing fails
                except Exception as e:
                    log_action(f"Error processing camera frame: {e}")
                    return frame  # Return original frame on error
        return None
    
    def handle_keyboard_input(self, key: int) -> bool:
        """Handle keyboard input. Returns False to quit"""
        
        if key == ord('q') or key == 27:  # 'q' or ESC
            return False
        
        elif key == ord(' '):  # Space - toggle camera
            if self.camera_active:
                self.stop_camera()
            else:
                self.start_camera()
        
        elif key == ord('n'):  # Next item
            self.menu_state.move_next()
            log_action(f"Keyboard: Moved to {self.menu_state.get_current_item()['name']}")
        
        elif key == ord('p'):  # Previous item
            self.menu_state.move_previous() 
            log_action(f"Keyboard: Moved to {self.menu_state.get_current_item()['name']}")
        
        elif key == ord('s'):  # Select current item
            self.menu_state.select_current_item()
            if self.menu_state.get_current_item()["name"] == "Exit":
                log_action("Exit selected via keyboard")
                return False
            log_action(f"Keyboard: Selected {self.menu_state.get_current_item()['name']}")
        
        elif key == ord('c'):  # Cancel last selection
            self.menu_state.cancel_selection()
            log_action("Keyboard: Cancelled last selection")
        
        elif key == 13:  # Enter - confirm order
            self.menu_state.confirm_order()
            log_action("Keyboard: Order confirmed")
            time.sleep(2)  # Show confirmation briefly
            self.menu_state.reset_menu()
        
        return True
    
    def run(self):
        """Main UI loop"""
        cv2.namedWindow(self.window_name, cv2.WINDOW_AUTOSIZE)
        cv2.resizeWindow(self.window_name, self.window_width, self.window_height)
        
        log_action("Menu UI started")
        
        try:
            while True:
                # Create background
                img = self.create_menu_background()
                
                # Draw UI components
                self.draw_menu_items(img)
                self.draw_order_summary(img)
                self.draw_gesture_instructions(img)
                self.draw_controls_help(img)
                
                # Draw camera feed
                camera_frame = self.get_current_camera_frame()
                self.draw_camera_feed(img, camera_frame)
                
                # Show status
                status_text = f"Camera: {'ON' if self.camera_active else 'OFF'}"
                status_color = (0, 255, 0) if self.camera_active else (0, 0, 255)
                cv2.putText(img, status_text, (self.window_width - 150, 30), 
                           self.font, 0.6, status_color, 2)
                
                # Show activation instruction if camera is off
                if not self.camera_active:
                    cv2.putText(img, "Press SPACE to activate gestures!", 
                               (self.window_width - 350, 60), 
                               self.font, 0.5, (0, 255, 255), 2)
                
                # Display the image
                cv2.imshow(self.window_name, img)
                
                # Handle input
                key = cv2.waitKey(30) & 0xFF
                if key != 255:  # Key was pressed
                    if not self.handle_keyboard_input(key):
                        break
                
                # Check if order was confirmed
                if self.menu_state.order_confirmed:
                    # Show confirmation message
                    conf_img = img.copy()
                    cv2.rectangle(conf_img, (300, 300), (900, 500), (0, 255, 0), -1)
                    cv2.rectangle(conf_img, (300, 300), (900, 500), (0, 0, 0), 3)
                    cv2.putText(conf_img, "ORDER CONFIRMED!", (400, 380), 
                               self.font, 1.2, (0, 0, 0), 3)
                    cv2.putText(conf_img, f"Total: {format_currency(self.menu_state.total_cost)}", 
                               (450, 420), self.font, 0.8, (0, 0, 0), 2)
                    cv2.putText(conf_img, "Thank you!", (500, 460), 
                               self.font, 0.8, (0, 0, 0), 2)
                    
                    cv2.imshow(self.window_name, conf_img)
                    cv2.waitKey(3000)  # Show for 3 seconds
                    
                    self.menu_state.reset_menu()
        
        except KeyboardInterrupt:
            log_action("Menu UI interrupted")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.stop_camera()
        cv2.destroyAllWindows()
        if hasattr(self, 'gesture_controller'):
            self.gesture_controller.cleanup()
        log_action("Menu UI cleaned up")

def main():
    """Main entry point for the OpenCV menu UI"""
    try:
        menu_ui = OpenCVMenuUI()
        menu_ui.run()
    except Exception as e:
        log_action(f"Menu UI error: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
