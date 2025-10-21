"""
AI Dining Virtual Menu System - Main Application
Face detection using OpenCV to trigger the menu system
Orchestrates the entire dining experience
"""

import cv2
import time
import subprocess
import sys
import os
import threading
from typing import Optional, Tuple
import numpy as np
from utils import log_action, MenuState

class FaceDetector:
    """OpenCV-based face detection system"""
    
    def __init__(self):
        # Initialize face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Detection parameters
        self.detection_threshold = 30  # Consecutive detections needed
        self.face_detected_count = 0
        self.person_present = False
        self.last_detection_time = 0
        self.detection_timeout = 5.0  # Seconds without detection to reset
        
        # Frame processing
        self.frame_skip = 2  # Process every nth frame for performance
        self.frame_count = 0
        
        log_action("Face detector initialized")
    
    def detect_faces(self, frame) -> Tuple[np.ndarray, int]:
        """
        Detect faces in the given frame
        Returns: (annotated_frame, number_of_faces)
        """
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50),  # Minimum face size
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        # Create annotated frame
        annotated_frame = frame.copy()
        
        # Draw rectangles around faces
        for (x, y, w, h) in faces:
            cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(annotated_frame, "Person Detected", (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return annotated_frame, len(faces)
    
    def update_detection_state(self, faces_detected: int) -> bool:
        """
        Update the detection state based on current detections
        Returns True if a person is confirmed present
        """
        current_time = time.time()
        
        if faces_detected > 0:
            self.face_detected_count += 1
            self.last_detection_time = current_time
            
            # Check if we've detected faces consistently
            if self.face_detected_count >= self.detection_threshold and not self.person_present:
                self.person_present = True
                log_action(f"Person detected! (after {self.face_detected_count} consecutive detections)")
                return True
                
        else:
            # No faces detected
            if current_time - self.last_detection_time > self.detection_timeout:
                if self.person_present:
                    log_action("Person left the table")
                    self.person_present = False
                self.face_detected_count = 0
        
        return False
    
    def process_frame(self, frame) -> Tuple[np.ndarray, bool]:
        """
        Process a single frame and update detection state
        Returns: (annotated_frame, person_just_detected)
        """
        self.frame_count += 1
        
        # Skip frames for performance
        if self.frame_count % self.frame_skip != 0:
            return frame, False
        
        # Detect faces
        annotated_frame, faces_detected = self.detect_faces(frame)
        
        # Update state
        person_just_detected = self.update_detection_state(faces_detected)
        
        # Add status text
        status_text = f"Person Present: {'Yes' if self.person_present else 'No'}"
        status_color = (0, 255, 0) if self.person_present else (0, 0, 255)
        
        cv2.putText(annotated_frame, status_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
        
        cv2.putText(annotated_frame, f"Detections: {self.face_detected_count}/{self.detection_threshold}", 
                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        return annotated_frame, person_just_detected

class AIDiningSystem:
    """Main AI Dining System orchestrator"""
    
    def __init__(self):
        self.face_detector = FaceDetector()
        self.menu_process = None
        self.menu_active = False
        self.camera_active = False
        
        log_action("AI Dining System initialized")
    
    def launch_menu_ui(self):
        """Launch the OpenCV menu UI in a separate thread"""
        try:
            if not self.menu_active:
                log_action("Launching OpenCV menu UI...")
                
                def run_menu():
                    from menu_ui import OpenCVMenuUI
                    menu_ui = OpenCVMenuUI("AI Dining Menu - Activated")
                    menu_ui.run()
                    self.menu_active = False  # Reset when menu closes
                
                # Start menu in separate thread
                menu_thread = threading.Thread(target=run_menu)
                menu_thread.daemon = True
                menu_thread.start()
                
                self.menu_active = True
                log_action("OpenCV Menu UI launched successfully")
                
        except Exception as e:
            log_action(f"Error launching menu UI: {e}")
            print(f"Error launching menu: {e}")
    
    def close_menu_ui(self):
        """Close the menu UI"""
        if self.menu_active:
            self.menu_active = False
            log_action("Menu UI closed")
        
        self.menu_process = None
    
    def run_face_detection(self):
        """Main face detection loop"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            log_action("Error: Could not open camera")
            print("Error: Could not open camera. Please check your webcam connection.")
            return
        
        self.camera_active = True
        log_action("Face detection started")
        
        print("AI Dining System Active!")
        print("- Monitoring for people at the dining table...")
        print("- Menu will launch automatically when someone sits down")
        print("- Press 'q' to quit, 'm' to manually launch menu, 'c' to close menu")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    log_action("Failed to read from camera")
                    break
                
                # Flip frame for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Process frame for face detection
                annotated_frame, person_detected = self.face_detector.process_frame(frame)
                
                # Launch menu if person detected
                if person_detected and not self.menu_active:
                    self.launch_menu_ui()
                
                # Add instructions to frame
                cv2.putText(annotated_frame, "AI Dining System - Face Detection", 
                           (10, annotated_frame.shape[0] - 80), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.putText(annotated_frame, "Press 'q' to quit, 'm' for menu, 'c' to close", 
                           (10, annotated_frame.shape[0] - 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.putText(annotated_frame, "Sit at the table to activate menu", 
                           (10, annotated_frame.shape[0] - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Display the frame
                cv2.imshow('AI Dining System - Face Detection', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    log_action("Quit key pressed")
                    break
                elif key == ord('m'):
                    if not self.menu_active:
                        log_action("Manual menu launch requested")
                        self.launch_menu_ui()
                    else:
                        log_action("Menu already active")
                elif key == ord('c'):
                    if self.menu_active:
                        log_action("Manual menu close requested")
                        self.close_menu_ui()
                    else:
                        log_action("No menu to close")
                
        except KeyboardInterrupt:
            log_action("System interrupted by user")
        
        except Exception as e:
            log_action(f"Error in face detection loop: {e}")
            print(f"Error: {e}")
        
        finally:
            # Cleanup
            cap.release()
            cv2.destroyAllWindows()
            self.close_menu_ui()
            self.camera_active = False
            log_action("Face detection stopped")

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = ['cv2', 'numpy', 'mediapipe']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'numpy':
                import numpy
            elif package == 'mediapipe':
                import mediapipe
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nPlease install them using:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def test_camera():
    """Test camera functionality"""
    print("Testing camera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Camera test failed - could not open camera")
        return False
    
    ret, frame = cap.read()
    cap.release()
    
    if ret:
        print("✅ Camera test passed")
        return True
    else:
        print("❌ Camera test failed - could not read frame")
        return False

def main():
    """Main entry point"""
    print("🍽️ AI Dining Virtual Menu System 🍽️")
    print("=" * 50)
    
    # Check dependencies
    print("Checking dependencies...")
    if not check_dependencies():
        return
    
    print("✅ All dependencies found")
    
    # Test camera
    if not test_camera():
        print("Please check your camera connection and try again.")
        return
    
    # Initialize and run the system
    try:
        dining_system = AIDiningSystem()
        dining_system.run_face_detection()
        
    except Exception as e:
        log_action(f"System error: {e}")
        print(f"System error: {e}")
    
    finally:
        print("\n👋 Thank you for using AI Dining System!")
        log_action("System shutdown")

if __name__ == "__main__":
    main()
