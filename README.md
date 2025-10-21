# 🍽️ AI Dining Virtual Menu System

An intelligent dining experience that uses computer vision and gesture recognition to provide a hands-free menu interaction system.

## 🎯 Features

- **Face Detection**: Automatically detects when someone sits at the dining table
- **Gesture Control**: Navigate menu using hand gestures (no touch required!)
- **OpenCV Menu UI**: Native desktop interface with real-time updates
- **Order Management**: Track selections and manage orders
- **Real-time Feedback**: Live camera feed with gesture recognition

## 🤚 Gesture Controls

| Gesture | Action | Description |
|---------|--------|-------------|
| ✊ **Fist** | Select | Select the highlighted menu item |
| ✋ **Open Palm** | Cancel | Cancel last selection |
| 👉 **Point Right** | Next | Move to next menu item |
| 👈 **Point Left** | Previous | Move to previous menu item |
| ✌️ **Peace Sign** | Confirm | Confirm and place order |

## 📋 Menu Items

- 🍕 **Pizza** - $12.99 - Delicious cheese pizza
- 🍔 **Burger** - $9.99 - Juicy beef burger with fries  
- 🍝 **Pasta** - $11.99 - Creamy alfredo pasta
- 🥤 **Drinks** - $3.99 - Soft drinks and beverages
- 🚪 **Exit** - Exit the menu system

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the System

```bash
python main.py
```

### 3. Using the System

1. **Automatic Mode**: Sit in front of the camera and the menu will launch automatically
2. **Manual Mode**: Press 'm' to manually launch the menu
3. **Gesture Control**: Use hand gestures to navigate the menu
4. **Manual Control**: Use the web interface buttons as backup
5. **Exit**: Press 'q' to quit or select "Exit" from menu

## 📁 Project Structure

```
AiDine/
├── main.py              # Face detection & system orchestration
├── menu_ui.py           # OpenCV floating menu interface
├── gesture_control.py   # MediaPipe hand gesture recognition
├── utils.py             # Helper functions & state management
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── orders/             # Order history (auto-created)
└── aidine_log.txt      # System logs (auto-created)
```

## 🔧 Technical Details

### Dependencies
- **OpenCV**: Face detection, camera handling, and UI rendering
- **MediaPipe**: Hand tracking and gesture recognition  
- **NumPy**: Numerical computations
- **Pandas**: Data handling

### System Workflow
1. `main.py` starts face detection using OpenCV
2. When face detected → launches `menu_ui.py` in separate window
3. `menu_ui.py` displays OpenCV-based menu with integrated camera feed
4. `gesture_control.py` processes hand gestures using MediaPipe
5. `utils.py` manages menu state and order history

## 🎮 Controls

### Camera Window (main.py)
- **q**: Quit the system
- **m**: Manually launch menu
- **c**: Close menu

### Menu Interface (OpenCV Window)
- **SPACE**: Start/Stop camera for gesture recognition
- **N**: Next menu item
- **P**: Previous menu item
- **S**: Select current item
- **C**: Cancel last selection
- **ENTER**: Confirm order
- **Q/ESC**: Quit menu

## 🔍 Troubleshooting

### Camera Issues
```bash
# Test camera separately
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error')"
```

### Dependency Issues
```bash
# Reinstall dependencies
pip uninstall opencv-python mediapipe
pip install -r requirements.txt
```

### Gesture Recognition Issues
- Ensure good lighting
- Keep hand clearly visible to camera
- Try different gestures if one isn't working
- Use manual controls as backup

### OpenCV UI Issues
```bash
# Test menu directly
python menu_ui.py

# Test OpenCV installation
python -c "import cv2; print('OpenCV version:', cv2.__version__)"
```

## 📊 Features in Detail

### Face Detection
- Uses OpenCV Haar Cascades
- Requires consistent detection before triggering
- Automatic timeout when person leaves

### Gesture Recognition  
- MediaPipe hand tracking
- Stable gesture filtering
- Cooldown between actions
- Visual feedback on camera feed

### Menu System
- Circular navigation (loops around)
- Order summary with total calculation
- Order history saved to JSON files
- Statistics tracking
- Keyboard shortcuts for accessibility

### UI Design
- Native OpenCV interface
- Real-time updates at 30 FPS
- Visual highlighting of current selection
- Integrated camera feed with gesture overlay
- Custom color scheme and typography

## 🎯 Future Enhancements

- [ ] Voice control integration
- [ ] Multiple person detection
- [ ] Payment system integration
- [ ] Nutritional information
- [ ] Customization options
- [ ] Multi-language support
- [ ] Kitchen notification system

## 🤝 Contributing

Feel free to contribute to this hackathon project! Areas for improvement:
- Additional gesture recognition
- UI/UX enhancements  
- Performance optimizations
- Additional menu features

## 📝 License

This project is open source and available under the MIT License.

## 🏆 Hackathon Details

Created for a hackathon focused on AI-powered dining experiences. The system demonstrates:
- Computer vision applications
- Human-computer interaction
- Real-time gesture recognition
- Web-based UI development
- System integration

---

**Enjoy your AI-powered dining experience! 🍽️✨**
