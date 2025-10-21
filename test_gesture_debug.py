"""
Gesture Recognition Debug Test
Test gesture recognition with detailed feedback and visualization
"""

import cv2
import time
from gesture_control import GestureRecognizer
from utils import log_action

def main():
    print("🤚 Gesture Recognition Debug Test")
    print("=" * 50)
    print("Instructions:")
    print("- Hold your hand clearly in front of the camera")
    print("- Try these gestures one by one:")
    print("  ✊ Fist (close all fingers)")
    print("  ✋ Open Palm (all fingers extended)")
    print("  👉 Point Right (index finger only)")
    print("  👈 Point Left (index finger only)")
    print("  ✌️ Peace Sign (index + middle fingers)")
    print("- Watch the console for detailed feedback")
    print("- Press 'q' to quit")
    print("-" * 50)
    
    recognizer = GestureRecognizer()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    frame_count = 0
    gesture_counts = {}
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process gesture with detailed feedback
            annotated_frame, gesture, confidence = recognizer.process_frame(frame)
            
            # Count gestures for statistics
            if gesture != "None":
                gesture_counts[gesture] = gesture_counts.get(gesture, 0) + 1
            
            # Add debug information to frame
            debug_y = 110
            cv2.putText(annotated_frame, f"Frame: {frame_count}", 
                       (10, debug_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            debug_y += 30
            cv2.putText(annotated_frame, f"Stable Gesture: {recognizer.get_stable_gesture()}", 
                       (10, debug_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            debug_y += 30
            cv2.putText(annotated_frame, f"History: {len(recognizer.gesture_history)}/5", 
                       (10, debug_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            # Show gesture statistics
            debug_y += 40
            cv2.putText(annotated_frame, "Detected Gestures:", 
                       (10, debug_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
            for i, (gest, count) in enumerate(gesture_counts.items()):
                debug_y += 20
                cv2.putText(annotated_frame, f"{gest}: {count}", 
                           (10, debug_y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
                if i >= 5:  # Limit display
                    break
            
            # Print detailed console feedback every 30 frames (about 1 second)
            if frame_count % 30 == 0:
                print(f"\n--- Frame {frame_count} Debug Info ---")
                print(f"Current Gesture: {gesture} (confidence: {confidence:.2f})")
                print(f"Stable Gesture: {recognizer.get_stable_gesture()}")
                print(f"History Buffer: {recognizer.gesture_history}")
                print(f"Last Action Time: {time.time() - recognizer.last_gesture_time:.1f}s ago")
                
                if gesture != "None":
                    print(f"✅ Gesture detected: {gesture}")
                    action = recognizer.get_action_from_gesture(gesture)
                    if action:
                        print(f"   → Would trigger action: {action}")
                else:
                    print("👋 No gesture detected - try holding your hand more clearly")
            
            # Show the frame
            cv2.imshow('Gesture Debug Test', annotated_frame)
            
            # Exit on 'q'
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()
        
        # Final statistics
        print("\n" + "=" * 50)
        print("📊 Test Results:")
        print(f"Total frames processed: {frame_count}")
        print("Gesture detection summary:")
        
        if gesture_counts:
            for gesture, count in sorted(gesture_counts.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / frame_count) * 100
                print(f"  {gesture}: {count} times ({percentage:.1f}%)")
        else:
            print("  No gestures detected")
            print("\n💡 Tips to improve detection:")
            print("  - Ensure good lighting")
            print("  - Hold hand 1-3 feet from camera")
            print("  - Make clear, distinct gestures")
            print("  - Keep hand steady for 2-3 seconds")

if __name__ == "__main__":
    main()
