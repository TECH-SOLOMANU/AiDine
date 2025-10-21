"""
Simple gesture recognition test
Test gestures independently to debug issues
"""

import cv2
import time
import sys
from gesture_control import GestureRecognizer

def test_gestures():
    """Test gesture recognition with detailed feedback"""
    print("🤚 Gesture Recognition Test")
    print("=" * 40)
    print("Gestures to test:")
    print("✊ Make a FIST")
    print("✋ Open PALM (all fingers extended)")
    print("👉 POINT with index finger")
    print("✌ PEACE sign (index + middle fingers)")
    print("Press 'q' to quit")
    print()
    
    recognizer = GestureRecognizer()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return False
    
    print("📷 Camera opened successfully")
    
    # Test counters
    gesture_counts = {}
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process gesture
            annotated_frame, current_gesture, confidence = recognizer.process_frame(frame)
            
            # Count gestures
            if current_gesture != "None":
                gesture_counts[current_gesture] = gesture_counts.get(current_gesture, 0) + 1
                print(f"🎯 Detected: {current_gesture} (confidence: {confidence:.2f}) - Count: {gesture_counts[current_gesture]}")
            
            # Add instruction text
            cv2.putText(annotated_frame, "Gesture Test - Try different hand gestures", 
                       (10, frame.shape[0] - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(annotated_frame, "Press 'q' to quit", 
                       (10, frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show frame count
            cv2.putText(annotated_frame, f"Frame: {frame_count}", 
                       (frame.shape[1] - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Display the frame
            cv2.imshow('Gesture Recognition Test', annotated_frame)
            
            # Check for quit
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\n⏹ Test interrupted by user")
    
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()
        
        # Print summary
        print("\n📊 Test Summary:")
        print("=" * 40)
        print(f"Total frames processed: {frame_count}")
        print("Gestures detected:")
        for gesture, count in gesture_counts.items():
            print(f"  {gesture}: {count} times")
        
        if gesture_counts:
            print("✅ Gesture recognition is working!")
            return True
        else:
            print("❌ No gestures detected. Possible issues:")
            print("  - Hand not visible to camera")
            print("  - Poor lighting conditions")
            print("  - MediaPipe not working properly")
            return False

def test_specific_gesture():
    """Test one specific gesture with detailed feedback"""
    print("🎯 Testing specific gesture recognition")
    print("Hold your hand steady and make gestures slowly")
    
    recognizer = GestureRecognizer()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            
            # Process with MediaPipe directly
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = recognizer.hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw landmarks
                    recognizer.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, recognizer.mp_hands.HAND_CONNECTIONS)
                    
                    # Get gesture
                    gesture, confidence = recognizer.recognize_gesture(hand_landmarks.landmark)
                    
                    # Check finger states
                    landmarks = hand_landmarks.landmark
                    fingers_up = [
                        recognizer.is_finger_extended(landmarks, 4, 3),   # Thumb
                        recognizer.is_finger_extended(landmarks, 8, 6),   # Index
                        recognizer.is_finger_extended(landmarks, 12, 10), # Middle
                        recognizer.is_finger_extended(landmarks, 16, 14), # Ring
                        recognizer.is_finger_extended(landmarks, 20, 18)  # Pinky
                    ]
                    
                    # Display detailed info
                    cv2.putText(frame, f"Gesture: {gesture}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.putText(frame, f"Confidence: {confidence:.2f}", (10, 70), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # Show finger states
                    finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
                    for i, (name, up) in enumerate(zip(finger_names, fingers_up)):
                        color = (0, 255, 0) if up else (0, 0, 255)
                        cv2.putText(frame, f"{name}: {'UP' if up else 'DOWN'}", 
                                   (10, 110 + i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    
                    # Show total fingers
                    total = sum(fingers_up)
                    cv2.putText(frame, f"Total fingers up: {total}", (10, 240), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            else:
                cv2.putText(frame, "No hand detected", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.putText(frame, "Place hand in front of camera", (10, 70), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
            
            cv2.imshow('Detailed Gesture Test', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    finally:
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()

def main():
    """Main test function"""
    print("Choose test mode:")
    print("1. Basic gesture test")
    print("2. Detailed finger analysis")
    
    try:
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "1":
            success = test_gestures()
            if success:
                print("\n🎉 Gesture recognition test passed!")
            else:
                print("\n❌ Gesture recognition test failed!")
        elif choice == "2":
            test_specific_gesture()
        else:
            print("Invalid choice")
            
    except KeyboardInterrupt:
        print("\n👋 Test cancelled by user")

if __name__ == "__main__":
    main()
