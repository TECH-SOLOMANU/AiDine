"""
🎭 GESTURE PRACTICE MODE
Interactive rehearsal for your presentation
"""

import cv2
import time
from gesture_control import GestureRecognizer

class GesturePracticeMode:
    def __init__(self):
        self.recognizer = GestureRecognizer()
        self.cap = None
        self.practice_sequence = [
            ("✊ FIST", "Make a closed fist to SELECT items"),
            ("👉 POINT RIGHT", "Point right to NAVIGATE forward"),
            ("👈 POINT LEFT", "Point left to NAVIGATE backward"),
            ("✋ OPEN PALM", "Show open palm to CANCEL"),
            ("✌️ PEACE", "Two fingers to CONFIRM order")
        ]
        self.current_step = 0
        self.gesture_detected = False
        
    def start_practice(self):
        """Start the gesture practice session"""
        print("🎯 GESTURE PRACTICE MODE STARTING...")
        print("Press ESC to exit, SPACE to skip gesture")
        print("=" * 50)
        
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("❌ Error: Could not open camera")
            return
            
        self.recognizer.start()
        
        while self.current_step < len(self.practice_sequence):
            self.practice_current_gesture()
            
        print("\n🎉 PRACTICE COMPLETE! You're ready to present!")
        self.cleanup()
        
    def practice_current_gesture(self):
        """Practice the current gesture in sequence"""
        gesture_name, description = self.practice_sequence[self.current_step]
        
        print(f"\n📋 STEP {self.current_step + 1}/5: {gesture_name}")
        print(f"📝 {description}")
        print("💡 Hold the gesture steady for 2-3 seconds")
        print("⌨️  Press SPACE to skip if gesture isn't working")
        
        self.gesture_detected = False
        start_time = time.time()
        
        while not self.gesture_detected:
            ret, frame = self.cap.read()
            if not ret:
                continue
                
            # Get gesture recognition
            gesture = self.recognizer.get_gesture(frame)
            
            # Draw instructions on frame
            cv2.putText(frame, f"Practice: {gesture_name}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, description, (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if gesture:
                cv2.putText(frame, f"Detected: {gesture}", (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                
                # Check if correct gesture
                expected_gestures = {
                    "✊ FIST": "select",
                    "👉 POINT RIGHT": "next", 
                    "👈 POINT LEFT": "previous",
                    "✋ OPEN PALM": "cancel",
                    "✌️ PEACE": "confirm"
                }
                
                if gesture == expected_gestures[gesture_name]:
                    cv2.putText(frame, "✅ CORRECT!", (10, 160), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
                    print(f"✅ Perfect! {gesture_name} detected correctly!")
                    time.sleep(1)  # Show success for 1 second
                    self.gesture_detected = True
                else:
                    cv2.putText(frame, "❌ Try again", (10, 160), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "No gesture detected", (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (128, 128, 128), 2)
            
            # Show time elapsed
            elapsed = int(time.time() - start_time)
            cv2.putText(frame, f"Time: {elapsed}s", (10, 200), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            cv2.imshow('Gesture Practice', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                print("\n🛑 Practice cancelled")
                self.cleanup()
                return
            elif key == ord(' '):  # SPACE to skip
                print(f"⏭️  Skipped {gesture_name}")
                self.gesture_detected = True
                
        self.current_step += 1
        
    def cleanup(self):
        """Clean up resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.recognizer.stop()

def main():
    print("🎭 AI DINING GESTURE PRACTICE MODE")
    print("=" * 40)
    print("This will help you practice your presentation gestures!")
    print("Make sure your camera is working and you have good lighting.")
    print("\nPress ENTER to start practicing...")
    input()
    
    practice = GesturePracticeMode()
    practice.start_practice()

if __name__ == "__main__":
    main()
