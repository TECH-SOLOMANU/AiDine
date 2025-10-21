"""
AI Dining Virtual Menu System - Test Suite
Test script to verify all components are working correctly
"""

import sys
import os
import subprocess
import time

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing imports...")
    
    tests = [
        ("OpenCV", "import cv2"),
        ("MediaPipe", "import mediapipe as mp"),
        ("NumPy", "import numpy as np"), 
        ("Pandas", "import pandas as pd"),
        ("Pillow", "from PIL import Image")
    ]
    
    failed = []
    
    for name, import_cmd in tests:
        try:
            exec(import_cmd)
            print(f"  ✅ {name}")
        except ImportError as e:
            print(f"  ❌ {name}: {e}")
            failed.append(name)
    
    return len(failed) == 0, failed

def test_camera():
    """Test camera functionality"""
    print("\n📷 Testing camera...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("  ❌ Cannot open camera")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret and frame is not None:
            print(f"  ✅ Camera working (frame shape: {frame.shape})")
            return True
        else:
            print("  ❌ Cannot read from camera")
            return False
            
    except Exception as e:
        print(f"  ❌ Camera error: {e}")
        return False

def test_face_detection():
    """Test face detection cascade"""
    print("\n👤 Testing face detection...")
    
    try:
        import cv2
        
        # Test if cascade file exists
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        
        if not os.path.exists(cascade_path):
            print(f"  ❌ Cascade file not found: {cascade_path}")
            return False
        
        # Load cascade
        face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if face_cascade.empty():
            print("  ❌ Failed to load face cascade")
            return False
        
        print("  ✅ Face detection cascade loaded")
        return True
        
    except Exception as e:
        print(f"  ❌ Face detection error: {e}")
        return False

def test_mediapipe():
    """Test MediaPipe hands module"""
    print("\n🤚 Testing MediaPipe...")
    
    try:
        import mediapipe as mp
        
        # Initialize hands
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Test with dummy data
        import numpy as np
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        results = hands.process(dummy_image)
        
        hands.close()
        
        print("  ✅ MediaPipe hands working")
        return True
        
    except Exception as e:
        print(f"  ❌ MediaPipe error: {e}")
        return False

def test_utils():
    """Test utility functions"""
    print("\n🔧 Testing utilities...")
    
    try:
        from utils import MenuState, log_action, format_currency
        
        # Test MenuState
        menu = MenuState()
        initial_item = menu.get_current_item()
        
        menu.move_next()
        next_item = menu.get_current_item()
        
        if initial_item != next_item:
            print("  ✅ Menu navigation working")
        else:
            print("  ❌ Menu navigation failed")
            return False
        
        # Test currency formatting
        formatted = format_currency(12.99)
        if formatted == "$12.99":
            print("  ✅ Currency formatting working")
        else:
            print(f"  ❌ Currency formatting failed: {formatted}")
            return False
        
        # Test logging
        log_action("Test log message")
        print("  ✅ Logging working")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Utils error: {e}")
        return False

def test_gesture_control():
    """Test gesture control module"""
    print("\n🎮 Testing gesture control...")
    
    try:
        from gesture_control import GestureRecognizer
        from utils import MenuState
        
        # Create recognizer
        recognizer = GestureRecognizer()
        
        # Test with dummy landmarks
        import mediapipe as mp
        
        # Create dummy landmarks (21 points for hand)
        dummy_landmarks = []
        for i in range(21):
            landmark = type('obj', (object,), {
                'x': 0.5, 'y': 0.5, 'z': 0.0
            })
            dummy_landmarks.append(landmark)
        
        # Test gesture recognition
        gesture, confidence = recognizer.recognize_gesture(dummy_landmarks)
        
        recognizer.cleanup()
        
        print(f"  ✅ Gesture recognition working (detected: {gesture})")
        return True
        
    except Exception as e:
        print(f"  ❌ Gesture control error: {e}")
        return False

def test_file_structure():
    """Test if all required files exist"""
    print("\n📁 Testing file structure...")
    
    required_files = [
        "main.py",
        "menu_ui.py", 
        "gesture_control.py",
        "utils.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} (missing)")
            missing.append(file)
    
    return len(missing) == 0, missing

def run_quick_demo():
    """Run a quick demo of the gesture recognition"""
    print("\n🎬 Running quick demo...")
    
    try:
        print("Starting 5-second gesture recognition demo...")
        print("Make gestures in front of your camera!")
        
        import cv2
        from gesture_control import GestureRecognizer
        
        recognizer = GestureRecognizer()
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("  ❌ Cannot open camera for demo")
            return False
        
        start_time = time.time()
        gestures_detected = []
        
        while time.time() - start_time < 5:
            ret, frame = cap.read()
            if not ret:
                continue
            
            frame = cv2.flip(frame, 1)
            annotated_frame, gesture, confidence = recognizer.process_frame(frame)
            
            if gesture != "None":
                gestures_detected.append(gesture)
            
            cv2.imshow('Quick Demo - Make Gestures!', annotated_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()
        
        unique_gestures = list(set(gestures_detected))
        print(f"  ✅ Demo completed! Gestures detected: {unique_gestures}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Demo error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 AI Dining System Test Suite")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    imports_ok, failed_imports = test_imports()
    all_passed &= imports_ok
    
    if not imports_ok:
        print(f"\n❌ Missing dependencies: {failed_imports}")
        print("Please run: pip install -r requirements.txt")
        return
    
    # Test file structure
    files_ok, missing_files = test_file_structure()
    all_passed &= files_ok
    
    if not files_ok:
        print(f"\n❌ Missing files: {missing_files}")
        return
    
    # Test components
    all_passed &= test_camera()
    all_passed &= test_face_detection()
    all_passed &= test_mediapipe()
    all_passed &= test_utils()
    all_passed &= test_gesture_control()
    
    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! System is ready to use.")
        
        # Ask if user wants to run demo
        try:
            response = input("\nWould you like to run a quick gesture demo? (y/n): ")
            if response.lower() in ['y', 'yes']:
                run_quick_demo()
        except KeyboardInterrupt:
            print("\nDemo skipped.")
        
        print("\n🚀 To start the system, run:")
        print("   python main.py")
        
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    
    print("\n📋 Test Summary:")
    print("- Import test:", "✅" if imports_ok else "❌")
    print("- File structure:", "✅" if files_ok else "❌") 
    print("- System components:", "✅" if all_passed else "❌")

if __name__ == "__main__":
    main()
