"""
🎨 BEAUTIFUL AI DINING MENU UI - Enhanced Version
Modern, attractive menu interface with stunning visual effects
"""

import cv2
import time
import threading
import math
from typing import Optional, Tuple, Dict, List
import numpy as np
from utils import MenuState, log_action, format_currency, get_order_statistics
from gesture_control import GestureController

class BeautifulMenuUI:
    """Beautiful OpenCV-based floating menu with modern design"""
    
    def __init__(self, window_name="✨ AI Dining Menu - Beautiful Edition"):
        self.window_name = window_name
        self.menu_state = MenuState()
        self.gesture_controller = GestureController(self.menu_state)
        
        # Enhanced UI settings with modern color palette
        self.window_width = 1400
        self.window_height = 900
        
        # Modern color scheme
        self.colors = {
            'background': (25, 25, 35),        # Dark navy
            'card_bg': (45, 50, 65),           # Slate blue
            'primary': (64, 224, 208),         # Turquoise
            'secondary': (255, 165, 0),        # Orange
            'accent': (138, 43, 226),          # Blue violet
            'success': (0, 255, 127),          # Spring green
            'text_primary': (255, 255, 255),   # White
            'text_secondary': (200, 200, 200), # Light gray
            'warning': (255, 193, 7),          # Amber
            'danger': (220, 53, 69),           # Red
            'gradient_start': (64, 224, 208),  # Turquoise
            'gradient_end': (138, 43, 226),    # Blue violet
        }
        
        # Enhanced fonts and styling
        self.fonts = {
            'title': cv2.FONT_HERSHEY_COMPLEX,
            'heading': cv2.FONT_HERSHEY_SIMPLEX,
            'body': cv2.FONT_HERSHEY_DUPLEX,
            'mono': cv2.FONT_HERSHEY_SIMPLEX
        }
        
        # Animation variables
        self.animation_time = 0
        self.pulse_phase = 0
        self.glow_intensity = 0
        
        # Camera settings
        self.camera_active = False
        self.cap = None
        self.gesture_thread = None
        self.stop_gesture_thread = False
        self.current_camera_frame = None
        
        # Layout settings
        self.header_height = 120
        self.footer_height = 80
        self.sidebar_width = 450
        self.card_margin = 20
        self.card_radius = 15
        
        log_action("Beautiful Menu UI initialized")
    
    def create_gradient_background(self) -> np.ndarray:
        """Create beautiful gradient background"""
        img = np.zeros((self.window_height, self.window_width, 3), dtype=np.uint8)
        
        # Create diagonal gradient
        for y in range(self.window_height):
            for x in range(self.window_width):
                # Calculate gradient factor (0.0 to 1.0)
                factor = (x + y) / (self.window_width + self.window_height)
                
                # Interpolate between gradient colors
                b = int(self.colors['background'][0] * (1 - factor) + self.colors['card_bg'][0] * factor)
                g = int(self.colors['background'][1] * (1 - factor) + self.colors['card_bg'][1] * factor)
                r = int(self.colors['background'][2] * (1 - factor) + self.colors['card_bg'][2] * factor)
                
                img[y, x] = [b, g, r]
        
        # Add subtle noise pattern
        noise = np.random.randint(-10, 10, (self.window_height, self.window_width, 3))
        img = cv2.add(img, noise.astype(np.uint8))
        
        return img
    
    def draw_rounded_rectangle(self, img: np.ndarray, pt1: Tuple[int, int], 
                              pt2: Tuple[int, int], color: Tuple[int, int, int], 
                              thickness: int = -1, radius: int = 15):
        """Draw rounded rectangle with smooth corners"""
        x1, y1 = pt1
        x2, y2 = pt2
        
        if thickness == -1:  # Filled rectangle
            # Main rectangle
            cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
            
            # Corner circles
            cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)
        else:  # Outline only
            # Draw lines and arcs for outline
            cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness)
            cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness)
            cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness)
            cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness)
            
            # Corner arcs
            cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
            cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
            cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
            cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)
    
    def draw_glowing_text(self, img: np.ndarray, text: str, position: Tuple[int, int],
                         font: int, scale: float, color: Tuple[int, int, int],
                         thickness: int = 2, glow_radius: int = 5):
        """Draw text with glowing effect"""
        x, y = position
        
        # Create glow effect with multiple layers
        for i in range(glow_radius, 0, -1):
            glow_color = tuple(int(c * 0.3 * (glow_radius - i + 1) / glow_radius) for c in color)
            cv2.putText(img, text, (x, y), font, scale, glow_color, thickness + i * 2)
        
        # Main text
        cv2.putText(img, text, (x, y), font, scale, color, thickness)
    
    def create_beautiful_header(self, img: np.ndarray):
        """Create stunning header with animations"""
        # Header background with gradient
        header_gradient = np.zeros((self.header_height, self.window_width, 3), dtype=np.uint8)
        for x in range(self.window_width):
            factor = x / self.window_width
            b = int(self.colors['gradient_start'][0] * (1 - factor) + self.colors['gradient_end'][0] * factor)
            g = int(self.colors['gradient_start'][1] * (1 - factor) + self.colors['gradient_end'][1] * factor)
            r = int(self.colors['gradient_start'][2] * (1 - factor) + self.colors['gradient_end'][2] * factor)
            header_gradient[:, x] = [b, g, r]
        
        # Apply gradient to header area
        img[0:self.header_height, :] = cv2.addWeighted(img[0:self.header_height, :], 0.3, header_gradient, 0.7, 0)
        
        # Animated title with pulsing effect
        self.pulse_phase += 0.1
        pulse_scale = 1.0 + 0.1 * math.sin(self.pulse_phase)
        
        title = "✨ AI DINING EXPERIENCE ✨"
        title_scale = 1.8 * pulse_scale
        title_size = cv2.getTextSize(title, self.fonts['title'], title_scale, 4)[0]
        title_x = (self.window_width - title_size[0]) // 2
        title_y = 50
        
        # Draw glowing title
        self.draw_glowing_text(img, title, (title_x, title_y), self.fonts['title'], 
                              title_scale, self.colors['text_primary'], 4, 8)
        
        # Subtitle with current time and animated dots
        dots = "." * (int(time.time() * 2) % 4)
        current_time = time.strftime("%H:%M:%S")
        subtitle = f"🕐 {current_time} | Gesture Control Active{dots}"
        subtitle_size = cv2.getTextSize(subtitle, self.fonts['body'], 0.8, 2)[0]
        subtitle_x = (self.window_width - subtitle_size[0]) // 2
        subtitle_y = 85
        
        cv2.putText(img, subtitle, (subtitle_x, subtitle_y), self.fonts['body'], 
                   0.8, self.colors['text_secondary'], 2)
        
        # Decorative line with animation
        line_y = self.header_height - 10
        self.animation_time += 0.05
        
        # Animated gradient line
        for x in range(0, self.window_width, 2):
            wave_height = 3 * math.sin(self.animation_time + x * 0.01)
            color_factor = (math.sin(self.animation_time + x * 0.005) + 1) / 2
            
            line_color = tuple(int(self.colors['primary'][i] * color_factor + 
                                 self.colors['secondary'][i] * (1 - color_factor)) for i in range(3))
            
            cv2.circle(img, (x, int(line_y + wave_height)), 2, line_color, -1)
    
    def draw_beautiful_menu_items(self, img: np.ndarray):
        """Draw menu items with beautiful card design"""
        menu_area_x = 40
        menu_area_y = self.header_height + 20
        card_width = self.window_width - self.sidebar_width - 80
        card_height = 100
        
        # Section title
        section_title = "🍽️ GOURMET MENU"
        self.draw_glowing_text(img, section_title, (menu_area_x, menu_area_y), 
                              self.fonts['heading'], 1.2, self.colors['primary'], 3, 5)
        
        y_offset = menu_area_y + 50
        
        # Enhanced menu items with emojis and descriptions
        enhanced_items = [
            {"emoji": "🍕", "name": "Artisan Pizza", "desc": "Wood-fired with premium toppings", "highlight": "Chef's Special"},
            {"emoji": "🍔", "name": "Gourmet Burger", "desc": "Wagyu beef with truffle mayo", "highlight": "Premium"},
            {"emoji": "🍝", "name": "Fresh Pasta", "desc": "Handmade with organic ingredients", "highlight": "Healthy"},
            {"emoji": "🥤", "name": "Craft Beverages", "desc": "Artisanal drinks & smoothies", "highlight": "Refreshing"},
            {"emoji": "🚪", "name": "Exit", "desc": "Complete your dining experience", "highlight": ""}
        ]
        
        for i, (item, enhanced) in enumerate(zip(self.menu_state.menu_items, enhanced_items)):
            is_current = (i == self.menu_state.current_item_index)
            
            # Card position
            card_x1 = menu_area_x
            card_y1 = y_offset
            card_x2 = card_x1 + card_width
            card_y2 = card_y1 + card_height
            
            # Card background with special effects for selected item
            if is_current:
                # Glowing selected card
                self.glow_intensity = (math.sin(time.time() * 8) + 1) / 2
                glow_color = tuple(int(c + (255 - c) * self.glow_intensity * 0.3) for c in self.colors['success'])
                
                # Draw glow effect
                for offset in range(8, 0, -1):
                    glow_alpha = 0.1 * (8 - offset) / 8
                    expanded_card = np.zeros_like(img)
                    self.draw_rounded_rectangle(expanded_card, 
                                              (card_x1 - offset, card_y1 - offset), 
                                              (card_x2 + offset, card_y2 + offset), 
                                              glow_color, -1, self.card_radius + offset)
                    img = cv2.addWeighted(img, 1.0, expanded_card, glow_alpha, 0)
                
                # Main selected card
                self.draw_rounded_rectangle(img, (card_x1, card_y1), (card_x2, card_y2), 
                                          self.colors['success'], -1, self.card_radius)
                
                # Border
                self.draw_rounded_rectangle(img, (card_x1, card_y1), (card_x2, card_y2), 
                                          self.colors['text_primary'], 3, self.card_radius)
                
                text_color = (0, 0, 0)  # Black text on bright background
                price_color = (0, 0, 100)
            else:
                # Regular card
                self.draw_rounded_rectangle(img, (card_x1, card_y1), (card_x2, card_y2), 
                                          self.colors['card_bg'], -1, self.card_radius)
                
                # Subtle border
                self.draw_rounded_rectangle(img, (card_x1, card_y1), (card_x2, card_y2), 
                                          self.colors['primary'], 2, self.card_radius)
                
                text_color = self.colors['text_primary']
                price_color = self.colors['secondary']
            
            # Content positioning
            content_x = card_x1 + 20
            emoji_size = 40
            
            # Large emoji
            emoji_scale = 2.0 if is_current else 1.5
            cv2.putText(img, enhanced["emoji"], (content_x, card_y1 + emoji_size), 
                       self.fonts['title'], emoji_scale, (255, 255, 255), 3)
            
            # Item name with enhanced styling
            name_x = content_x + 80
            name_y = card_y1 + 35
            name_scale = 1.0 if is_current else 0.9
            
            cv2.putText(img, enhanced["name"], (name_x, name_y), 
                       self.fonts['heading'], name_scale, text_color, 2)
            
            # Price with special formatting
            price_text = format_currency(item['price'])
            price_x = card_x2 - 120
            cv2.putText(img, price_text, (price_x, name_y), 
                       self.fonts['heading'], 1.1, price_color, 3)
            
            # Description
            desc_y = card_y1 + 65
            cv2.putText(img, enhanced["desc"], (name_x, desc_y), 
                       self.fonts['body'], 0.6, text_color, 1)
            
            # Highlight badge
            if enhanced["highlight"] and not item['name'] == 'Exit':
                badge_x = card_x2 - 200
                badge_y = card_y1 + 15
                badge_color = self.colors['warning'] if enhanced["highlight"] == "Premium" else self.colors['accent']
                
                cv2.putText(img, f"🌟 {enhanced['highlight']}", (badge_x, badge_y), 
                           self.fonts['body'], 0.5, badge_color, 1)
            
            # Selection indicator
            if is_current:
                indicator_text = "👆 SELECTED 👆"
                indicator_size = cv2.getTextSize(indicator_text, self.fonts['body'], 0.8, 2)[0]
                indicator_x = card_x2 - indicator_size[0] - 20
                indicator_y = card_y2 - 15
                
                self.draw_glowing_text(img, indicator_text, (indicator_x, indicator_y), 
                                     self.fonts['body'], 0.8, (255, 255, 0), 2, 3)
            
            y_offset += card_height + self.card_margin
    
    def draw_beautiful_order_summary(self, img: np.ndarray):
        """Draw order summary with beautiful design"""
        sidebar_x = self.window_width - self.sidebar_width + 20
        sidebar_y = self.header_height + 20
        sidebar_width = self.sidebar_width - 40
        
        # Section title
        title = "🛒 YOUR ORDER"
        self.draw_glowing_text(img, title, (sidebar_x, sidebar_y), 
                              self.fonts['heading'], 1.2, self.colors['secondary'], 3, 5)
        
        # Order panel background
        panel_y = sidebar_y + 50
        panel_height = 350
        
        self.draw_rounded_rectangle(img, (sidebar_x - 10, panel_y), 
                                   (sidebar_x + sidebar_width + 10, panel_y + panel_height), 
                                   self.colors['card_bg'], -1, self.card_radius)
        
        # Border with gradient effect
        self.draw_rounded_rectangle(img, (sidebar_x - 10, panel_y), 
                                   (sidebar_x + sidebar_width + 10, panel_y + panel_height), 
                                   self.colors['primary'], 3, self.card_radius)
        
        content_y = panel_y + 40
        
        if self.menu_state.selected_items:
            # Items list with beautiful formatting
            for i, item in enumerate(self.menu_state.selected_items):
                item_y = content_y + i * 35
                
                # Item number circle
                cv2.circle(img, (sidebar_x + 15, item_y - 5), 12, self.colors['accent'], -1)
                cv2.putText(img, str(i + 1), (sidebar_x + 10, item_y), 
                           self.fonts['mono'], 0.6, self.colors['text_primary'], 2)
                
                # Item details
                item_text = f"{item['name']}"
                cv2.putText(img, item_text, (sidebar_x + 40, item_y), 
                           self.fonts['body'], 0.7, self.colors['text_primary'], 1)
                
                # Price aligned right
                price_text = format_currency(item['price'])
                price_size = cv2.getTextSize(price_text, self.fonts['body'], 0.7, 2)[0]
                price_x = sidebar_x + sidebar_width - price_size[0]
                cv2.putText(img, price_text, (price_x, item_y), 
                           self.fonts['body'], 0.7, self.colors['warning'], 2)
            
            # Separator line
            separator_y = content_y + len(self.menu_state.selected_items) * 35 + 20
            cv2.line(img, (sidebar_x, separator_y), (sidebar_x + sidebar_width, separator_y), 
                    self.colors['primary'], 2)
            
            # Total with emphasis
            total_y = separator_y + 40
            total_text = f"TOTAL: {format_currency(self.menu_state.total_cost)}"
            self.draw_glowing_text(img, total_text, (sidebar_x, total_y), 
                                 self.fonts['heading'], 1.0, self.colors['success'], 3, 6)
            
            # Items count
            items_text = f"📦 {len(self.menu_state.selected_items)} items selected"
            cv2.putText(img, items_text, (sidebar_x, total_y + 35), 
                       self.fonts['body'], 0.6, self.colors['text_secondary'], 1)
            
            # Order status
            if len(self.menu_state.selected_items) >= 3:
                status_text = "🎉 Great selection!"
                status_color = self.colors['success']
            elif len(self.menu_state.selected_items) >= 1:
                status_text = "👍 Keep adding items"
                status_color = self.colors['warning']
            else:
                status_text = "🍽️ Start your order"
                status_color = self.colors['text_secondary']
                
            cv2.putText(img, status_text, (sidebar_x, total_y + 60), 
                       self.fonts['body'], 0.6, status_color, 1)
            
        else:
            # Empty order message
            empty_msgs = [
                "🍽️ No items yet",
                "",
                "Use gestures to add",
                "delicious items to",
                "your order!",
                "",
                "👆 Point and select",
                "👊 Fist to choose",
                "✌️ Peace to confirm"
            ]
            
            for i, msg in enumerate(empty_msgs):
                msg_y = content_y + i * 25
                if msg:  # Skip empty lines
                    color = self.colors['secondary'] if i == 0 else self.colors['text_secondary']
                    scale = 0.8 if i == 0 else 0.6
                    cv2.putText(img, msg, (sidebar_x, msg_y), 
                               self.fonts['body'], scale, color, 1)
    
    def draw_gesture_panel(self, img: np.ndarray):
        """Draw gesture instructions with beautiful icons"""
        sidebar_x = self.window_width - self.sidebar_width + 20
        panel_y = self.header_height + 420
        sidebar_width = self.sidebar_width - 40
        panel_height = 220
        
        # Panel title
        title = "🤚 GESTURE CONTROLS"
        self.draw_glowing_text(img, title, (sidebar_x, panel_y), 
                              self.fonts['heading'], 1.0, self.colors['accent'], 2, 4)
        
        # Panel background
        panel_bg_y = panel_y + 30
        self.draw_rounded_rectangle(img, (sidebar_x - 10, panel_bg_y), 
                                   (sidebar_x + sidebar_width + 10, panel_bg_y + panel_height), 
                                   self.colors['card_bg'], -1, self.card_radius)
        
        self.draw_rounded_rectangle(img, (sidebar_x - 10, panel_bg_y), 
                                   (sidebar_x + sidebar_width + 10, panel_bg_y + panel_height), 
                                   self.colors['accent'], 2, self.card_radius)
        
        # Beautiful gesture instructions
        gestures = [
            {"icon": "👊", "action": "Select Item", "desc": "Make a fist"},
            {"icon": "✋", "action": "Cancel", "desc": "Open palm"},
            {"icon": "👉", "action": "Next Item", "desc": "Point right"},
            {"icon": "👈", "action": "Previous", "desc": "Point left"},
            {"icon": "✌️", "action": "Confirm", "desc": "Peace sign"}
        ]
        
        content_y = panel_bg_y + 30
        
        for i, gesture in enumerate(gestures):
            gesture_y = content_y + i * 35
            
            # Gesture icon with glow
            icon_x = sidebar_x + 10
            cv2.putText(img, gesture["icon"], (icon_x, gesture_y), 
                       self.fonts['title'], 1.2, self.colors['text_primary'], 2)
            
            # Action name
            action_x = sidebar_x + 60
            cv2.putText(img, gesture["action"], (action_x, gesture_y), 
                       self.fonts['body'], 0.7, self.colors['primary'], 2)
            
            # Description
            desc_x = sidebar_x + 180
            cv2.putText(img, gesture["desc"], (desc_x, gesture_y), 
                       self.fonts['body'], 0.5, self.colors['text_secondary'], 1)
    
    def draw_camera_feed_beautiful(self, img: np.ndarray):
        """Draw camera feed with beautiful styling"""
        camera_x = 40
        camera_y = self.window_height - 280
        feed_width = 320
        feed_height = 240
        
        # Camera panel background
        self.draw_rounded_rectangle(img, (camera_x - 10, camera_y - 40), 
                                   (camera_x + feed_width + 10, camera_y + feed_height + 10), 
                                   self.colors['card_bg'], -1, self.card_radius)
        
        # Title
        camera_title = "📹 LIVE CAMERA FEED"
        self.draw_glowing_text(img, camera_title, (camera_x, camera_y - 15), 
                              self.fonts['body'], 0.8, self.colors['primary'], 2, 3)
        
        if self.current_camera_frame is not None:
            # Process and display camera feed
            resized_frame = cv2.resize(self.current_camera_frame, (feed_width, feed_height))
            
            # Add rounded corners effect
            mask = np.zeros(resized_frame.shape[:2], dtype=np.uint8)
            self.draw_rounded_rectangle(mask, (0, 0), (feed_width, feed_height), 255, -1, 10)
            
            # Apply mask
            masked_frame = cv2.bitwise_and(resized_frame, resized_frame, mask=mask)
            
            # Blend with background
            roi = img[camera_y:camera_y + feed_height, camera_x:camera_x + feed_width]
            roi_masked = cv2.bitwise_and(roi, roi, mask=cv2.bitwise_not(mask))
            final_frame = cv2.add(roi_masked, masked_frame)
            
            img[camera_y:camera_y + feed_height, camera_x:camera_x + feed_width] = final_frame
            
            # Active indicator with pulsing effect
            pulse = int(128 + 127 * math.sin(time.time() * 6))
            indicator_color = (0, pulse, 0)
            cv2.circle(img, (camera_x + feed_width - 20, camera_y + 20), 8, indicator_color, -1)
            cv2.putText(img, "LIVE", (camera_x + feed_width - 50, camera_y + 45), 
                       self.fonts['mono'], 0.4, indicator_color, 1)
            
        else:
            # Camera off display
            self.draw_rounded_rectangle(img, (camera_x, camera_y), 
                                       (camera_x + feed_width, camera_y + feed_height), 
                                       (30, 30, 30), -1, 10)
            
            # Camera off message
            off_msgs = ["📷 Camera Off", "", "Press SPACE", "to activate", "gesture control"]
            for i, msg in enumerate(off_msgs):
                if msg:
                    msg_y = camera_y + feed_height//2 - 40 + i * 25
                    msg_size = cv2.getTextSize(msg, self.fonts['body'], 0.6, 1)[0]
                    msg_x = camera_x + (feed_width - msg_size[0]) // 2
                    
                    color = self.colors['warning'] if i == 0 else self.colors['text_secondary']
                    cv2.putText(img, msg, (msg_x, msg_y), self.fonts['body'], 0.6, color, 1)
    
    def draw_status_bar(self, img: np.ndarray):
        """Draw beautiful status bar at bottom"""
        status_height = 60
        status_y = self.window_height - status_height
        
        # Status bar background
        status_bg = np.zeros((status_height, self.window_width, 3), dtype=np.uint8)
        for x in range(self.window_width):
            factor = x / self.window_width
            b = int(self.colors['card_bg'][0] * (1 - factor) + self.colors['background'][0] * factor)
            g = int(self.colors['card_bg'][1] * (1 - factor) + self.colors['background'][1] * factor)
            r = int(self.colors['card_bg'][2] * (1 - factor) + self.colors['background'][2] * factor)
            status_bg[:, x] = [b, g, r]
        
        img[status_y:, :] = status_bg
        
        # Status information
        status_items = [
            f"⌨️ SPACE: Camera",
            f"🔄 N/P: Navigate", 
            f"✅ S: Select",
            f"❌ C: Cancel",
            f"🚪 Q: Exit"
        ]
        
        item_width = self.window_width // len(status_items)
        
        for i, item in enumerate(status_items):
            item_x = i * item_width + 20
            item_y = status_y + 35
            
            cv2.putText(img, item, (item_x, item_y), self.fonts['mono'], 0.5, 
                       self.colors['text_secondary'], 1)
    
    def render_frame(self) -> np.ndarray:
        """Render complete beautiful frame"""
        # Create gradient background
        img = self.create_gradient_background()
        
        # Draw all components
        self.create_beautiful_header(img)
        self.draw_beautiful_menu_items(img)
        self.draw_beautiful_order_summary(img)
        self.draw_gesture_panel(img)
        self.draw_camera_feed_beautiful(img)
        self.draw_status_bar(img)
        
        return img
    
    def start_camera(self):
        """Start camera for gesture recognition"""
        if not self.camera_active:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                self.camera_active = True
                self.stop_gesture_thread = False
                self.gesture_thread = threading.Thread(target=self.gesture_loop)
                self.gesture_thread.start()
                log_action("Beautiful menu camera started")
            else:
                log_action("Failed to start camera for beautiful menu")
    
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
                self.current_camera_frame = None
            
            log_action("Beautiful menu camera stopped")
    
    def gesture_loop(self):
        """Enhanced gesture recognition loop"""
        while self.camera_active and not self.stop_gesture_thread:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    frame = cv2.flip(frame, 1)
                    self.current_camera_frame = frame.copy()
                    
                    try:
                        # Process gesture
                        result = self.gesture_controller.gesture_recognizer.process_frame(frame)
                        if result and len(result) >= 3:
                            annotated_frame, gesture, confidence = result
                            self.current_camera_frame = annotated_frame
                            
                            # Process gesture for menu actions
                            if gesture != "None":
                                action_performed = self.gesture_controller.process_gesture(gesture)
                                if action_performed and self.menu_state.get_current_item()["name"] == "Exit":
                                    log_action("Exit selected via gesture in beautiful menu")
                                    break
                        else:
                            log_action("Warning: Invalid gesture processing result in beautiful menu")
                            
                    except Exception as e:
                        log_action(f"Gesture processing error in beautiful menu: {e}")
                        
                time.sleep(0.03)  # ~30 FPS
            else:
                time.sleep(0.1)
    
    def run(self):
        """Run the beautiful menu interface"""
        log_action("Starting Beautiful AI Dining Menu")
        
        cv2.namedWindow(self.window_name, cv2.WINDOW_AUTOSIZE)
        
        running = True
        while running:
            # Render beautiful frame
            frame = self.render_frame()
            
            # Display frame
            cv2.imshow(self.window_name, frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):  # Space - toggle camera
                if self.camera_active:
                    self.stop_camera()
                else:
                    self.start_camera()
                    
            elif key == ord('n'):  # Next item
                self.menu_state.next_item()
                log_action("Next item (keyboard)")
                
            elif key == ord('p'):  # Previous item
                self.menu_state.previous_item()
                log_action("Previous item (keyboard)")
                
            elif key == ord('s'):  # Select item
                current_item = self.menu_state.get_current_item()
                if current_item["name"] == "Exit":
                    running = False
                else:
                    self.menu_state.add_item(current_item)
                    log_action(f"Selected {current_item['name']} (keyboard)")
                    
            elif key == ord('c'):  # Cancel last selection
                self.menu_state.remove_last_item()
                log_action("Cancelled last selection (keyboard)")
                
            elif key == 13:  # Enter - confirm order
                if self.menu_state.selected_items:
                    log_action("Order confirmed via keyboard")
                    self.show_order_confirmation()
                    
            elif key == ord('q') or key == 27:  # Q or ESC - quit
                running = False
        
        # Cleanup
        self.stop_camera()
        cv2.destroyAllWindows()
        log_action("Beautiful AI Dining Menu closed")
    
    def show_order_confirmation(self):
        """Show beautiful order confirmation"""
        confirmation_window = "Order Confirmation"
        cv2.namedWindow(confirmation_window, cv2.WINDOW_AUTOSIZE)
        
        # Create confirmation frame
        conf_img = np.full((400, 600, 3), self.colors['background'], dtype=np.uint8)
        
        # Title
        title = "🎉 ORDER CONFIRMED! 🎉"
        title_size = cv2.getTextSize(title, self.fonts['title'], 1.2, 3)[0]
        title_x = (600 - title_size[0]) // 2
        self.draw_glowing_text(conf_img, title, (title_x, 60), self.fonts['title'], 
                              1.2, self.colors['success'], 3, 8)
        
        # Order details
        y_offset = 120
        cv2.putText(conf_img, "Your Order:", (50, y_offset), self.fonts['heading'], 1.0, 
                   self.colors['text_primary'], 2)
        
        y_offset += 40
        for item in self.menu_state.selected_items:
            item_text = f"• {item['name']} - {format_currency(item['price'])}"
            cv2.putText(conf_img, item_text, (70, y_offset), self.fonts['body'], 0.7, 
                       self.colors['text_secondary'], 1)
            y_offset += 30
        
        # Total
        total_text = f"Total: {format_currency(self.menu_state.total_cost)}"
        cv2.putText(conf_img, total_text, (50, y_offset + 20), self.fonts['heading'], 1.0, 
                   self.colors['warning'], 2)
        
        # Thank you message
        thanks = "Thank you for dining with us!"
        thanks_size = cv2.getTextSize(thanks, self.fonts['body'], 0.8, 2)[0]
        thanks_x = (600 - thanks_size[0]) // 2
        cv2.putText(conf_img, thanks, (thanks_x, y_offset + 80), self.fonts['body'], 0.8, 
                   self.colors['primary'], 2)
        
        # Show confirmation
        cv2.imshow(confirmation_window, conf_img)
        cv2.waitKey(3000)  # Show for 3 seconds
        cv2.destroyWindow(confirmation_window)

def main():
    """Main function to run beautiful menu"""
    menu = BeautifulMenuUI()
    menu.run()

if __name__ == "__main__":
    main()
