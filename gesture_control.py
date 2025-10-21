"""
AI Dining Virtual Menu System - Gesture Control
Hand tracking and gesture recognition using MediaPipe
Gesture mappings: Fist=Select, Open Palm=Cancel, Point Right=Next, Point Left=Previous, Peace=Confirm
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from typing import Tuple, Optional, Dict
from utils import log_action

class GestureRecognizer:
    """Hand gesture recognition using MediaPipe"""
    
    def __init__(self):
        # Initialize MediaPipe
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Configure hands detection - Relaxed settings for better detection
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,  # Only track one hand for simplicity
            min_detection_confidence=0.5,  # Lower threshold for easier detection
            min_tracking_confidence=0.3    # Lower threshold for easier tracking
        )
        
        # Gesture state management
        self.current_gesture = "None"
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.5  # Reduced cooldown for more responsive gestures
        self.gesture_confidence = 0.0
        
        # Gesture history for stability - Reduced for more responsiveness
        self.gesture_history = []
        self.history_size = 3  # Smaller history for faster response
        
        log_action("Gesture recognizer initialized with relaxed settings")
    
    def calculate_distance(self, point1, point2) -> float:
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def is_finger_extended(self, landmarks, finger_tip_id: int, finger_pip_id: int) -> bool:
        """Check if a finger is extended by comparing tip and PIP joint positions"""
        try:
            tip = landmarks[finger_tip_id]
            pip = landmarks[finger_pip_id]
            
            # For thumb, check x-coordinate (horizontal extension)
            if finger_tip_id == 4:  # Thumb tip
                mcp = landmarks[2]  # Thumb MCP joint
                return abs(tip.x - mcp.x) > 0.04  # More lenient threshold
            
            # For other fingers, check y-coordinate (vertical extension)
            # More lenient threshold for finger extension
            return tip.y < pip.y - 0.02
            
        except Exception:
            return False
    
    def recognize_gesture(self, landmarks) -> Tuple[str, float]:
        """
        Recognize hand gesture based on landmark positions
        Returns: (gesture_name, confidence_score)
        """
        try:
            # Get key landmarks
            wrist = landmarks[0]
            thumb_tip = landmarks[4]
            index_tip = landmarks[8]
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]
            pinky_tip = landmarks[20]
            
            # Check which fingers are extended
            fingers_up = [
                self.is_finger_extended(landmarks, 4, 3),   # Thumb
                self.is_finger_extended(landmarks, 8, 6),   # Index
                self.is_finger_extended(landmarks, 12, 10), # Middle
                self.is_finger_extended(landmarks, 16, 14), # Ring
                self.is_finger_extended(landmarks, 20, 18)  # Pinky
            ]
            
            total_fingers = sum(fingers_up)
            
            # Debug info
            finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
            fingers_debug = [f"{name}:{up}" for name, up in zip(finger_names, fingers_up)]
            
            # FIST - No fingers or only thumb extended
            if total_fingers == 0 or (total_fingers == 1 and fingers_up[0]):
                return "Fist", 0.9
            
            # OPEN PALM - All fingers extended
            elif total_fingers >= 4:
                return "Open_Palm", 0.9
            
            # PEACE SIGN - Index and middle finger up, others down
            elif fingers_up[1] and fingers_up[2] and not fingers_up[3] and not fingers_up[4]:
                return "Peace", 0.95
            
            # POINTING - Only index finger up (with or without thumb)
            elif fingers_up[1] and not fingers_up[2] and not fingers_up[3] and not fingers_up[4]:
                # Determine direction based on hand orientation
                hand_center_x = (landmarks[0].x + landmarks[9].x) / 2
                
                if index_tip.x > hand_center_x + 0.05:  # Pointing right
                    return "Pointing_Right", 0.85
                elif index_tip.x < hand_center_x - 0.05:  # Pointing left
                    return "Pointing_Left", 0.85
                else:
                    return "Pointing_Forward", 0.8
            
            # OK SIGN - Thumb and index forming circle, others extended
            elif fingers_up[2] and fingers_up[3] and fingers_up[4]:
                thumb_index_distance = self.calculate_distance(thumb_tip, index_tip)
                if thumb_index_distance < 0.05:  # Close together
                    return "OK_Sign", 0.8
            
            # Default case
            else:
                return "Unknown", 0.3
                
        except Exception as e:
            log_action(f"Error in gesture recognition: {e}")
            return "Error", 0.0
    
    def add_to_history(self, gesture: str):
        """Add gesture to history for stability filtering"""
        self.gesture_history.append(gesture)
        if len(self.gesture_history) > self.history_size:
            self.gesture_history.pop(0)
    
    def get_stable_gesture(self) -> str:
        """Get the most common gesture from recent history"""
        if not self.gesture_history:
            return "None"
        
        # Count occurrences
        gesture_count = {}
        for gesture in self.gesture_history:
            gesture_count[gesture] = gesture_count.get(gesture, 0) + 1
        
        # Return most common gesture if it appears at least 2 times (more responsive)
        most_common = max(gesture_count, key=gesture_count.get)
        if gesture_count[most_common] >= 2:
            return most_common
        
        return "None"
    
    def process_frame(self, frame) -> Tuple[np.ndarray, str, float]:
        """
        Process a video frame and detect gestures
        Returns: (annotated_frame, gesture, confidence)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        # Create a copy for annotation
        annotated_frame = frame.copy()
        
        current_time = time.time()
        gesture = "None"
        confidence = 0.0
        
        # Draw hand landmarks and recognize gestures
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw landmarks
                self.mp_drawing.draw_landmarks(
                    annotated_frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Recognize gesture
                gesture, confidence = self.recognize_gesture(hand_landmarks.landmark)
                
                # Add to history for stability
                self.add_to_history(gesture)
                
                # Get stable gesture
                stable_gesture = self.get_stable_gesture()
                
                # Update current gesture with cooldown
                if (stable_gesture != "None" and 
                    stable_gesture != self.current_gesture and 
                    current_time - self.last_gesture_time > self.gesture_cooldown):
                    
                    self.current_gesture = stable_gesture
                    self.gesture_confidence = confidence
                    self.last_gesture_time = current_time
                    
                    log_action(f"Gesture detected: {stable_gesture} (confidence: {confidence:.2f})")
                
                # Display gesture info on frame with more details
                cv2.putText(annotated_frame, f"Current: {stable_gesture}", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Confidence: {confidence:.2f}", 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.putText(annotated_frame, f"Active: {self.current_gesture}", 
                           (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                
                # Show gesture history for debugging
                history_text = f"History: {self.gesture_history[-3:]}"
                cv2.putText(annotated_frame, history_text, 
                           (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        else:
            # No hands detected
            cv2.putText(annotated_frame, "No hand detected", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(annotated_frame, "Make sure hand is visible", 
                       (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
        
        return annotated_frame, self.current_gesture, self.gesture_confidence
    
    def get_action_from_gesture(self, gesture: str) -> Optional[str]:
        """
        Map gesture to menu action
        Returns the action string or None if no action
        """
        gesture_mapping = {
            "Fist": "select",
            "Open_Palm": "cancel", 
            "Pointing_Right": "next",
            "Pointing_Left": "previous",
            "Peace": "confirm"
        }
        
        return gesture_mapping.get(gesture, None)
    
    def cleanup(self):
        """Clean up MediaPipe resources"""
        self.hands.close()
        log_action("Gesture recognizer cleaned up")

class GestureController:
    """High-level controller for gesture-based menu navigation"""
    
    def __init__(self, menu_state):
        self.gesture_recognizer = GestureRecognizer()
        self.menu_state = menu_state
        self.last_action_time = 0
        self.action_cooldown = 0.8  # Reduced cooldown for more responsive actions
        
        log_action("Gesture controller initialized with reduced cooldown")
    
    def process_gesture(self, gesture: str) -> bool:
        """
        Process a detected gesture and perform corresponding menu action
        Returns True if an action was performed
        """
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_action_time < self.action_cooldown:
            return False
        
        action = self.gesture_recognizer.get_action_from_gesture(gesture)
        
        if action:
            if action == "select":
                self.menu_state.select_current_item()
                log_action(f"Action: Selected {self.menu_state.get_current_item()['name']}")
                
            elif action == "cancel":
                self.menu_state.cancel_selection()
                log_action("Action: Cancelled last selection")
                
            elif action == "next":
                self.menu_state.move_next()
                log_action(f"Action: Moved to {self.menu_state.get_current_item()['name']}")
                
            elif action == "previous":
                self.menu_state.move_previous()
                log_action(f"Action: Moved to {self.menu_state.get_current_item()['name']}")
                
            elif action == "confirm":
                self.menu_state.confirm_order()
                log_action("Action: Order confirmed")
            
            self.last_action_time = current_time
            return True
        
        return False
    
    def cleanup(self):
        """Clean up resources"""
        self.gesture_recognizer.cleanup()

def test_gesture_recognition():
    """Test the gesture recognition with webcam"""
    print("Testing gesture recognition...")
    print("Gestures to test:")
    print("✊ Fist - Select")
    print("✋ Open Palm - Cancel") 
    print("👉 Point Right - Next")
    print("👈 Point Left - Previous")
    print("✌ Peace Sign - Confirm")
    print("Press 'q' to quit")
    
    recognizer = GestureRecognizer()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam")
        return
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process gesture
            annotated_frame, gesture, confidence = recognizer.process_frame(frame)
            
            # Show the frame
            cv2.imshow('Gesture Recognition Test', annotated_frame)
            
            # Exit on 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()

if __name__ == "__main__":
    test_gesture_recognition()
