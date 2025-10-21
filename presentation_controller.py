"""
🎪 LIVE PRESENTATION CONTROLLER
Easy switching between demo modes during your presentation
"""

import subprocess
import sys
import time

class PresentationController:
    def __init__(self):
        self.modes = {
            '1': {
                'name': 'Beautiful Menu UI ✨',
                'script': 'beautiful_menu.py',
                'description': 'Stunning modern design with animations'
            },
            '2': {
                'name': 'Face Detection Demo',
                'script': 'main.py',
                'description': 'Auto-launches menu when person sits down'
            },
            '3': {
                'name': 'AR Overlay Menu',
                'script': 'ar_menu.py', 
                'description': 'Floating menu over camera feed'
            },
            '4': {
                'name': 'Hologram Display',
                'script': 'quick_hologram.py',
                'description': 'For smartphone pyramid projection'
            },
            '5': {
                'name': 'Gesture Practice',
                'script': 'gesture_practice.py',
                'description': 'Practice gestures before presenting'
            },
            '6': {
                'name': 'Regular Menu UI',
                'script': 'menu_ui.py',
                'description': 'Standard desktop version'
            }
        }
        
    def show_menu(self):
        """Display the presentation menu"""
        print("\n" + "="*60)
        print("🎪 AI DINING PRESENTATION CONTROLLER")
        print("="*60)
        print("Choose your demo mode:")
        print()
        
        for key, mode in self.modes.items():
            print(f"{key}. {mode['name']}")
            print(f"   {mode['description']}")
            print()
        
        print("0. Exit")
        print("="*60)
        
    def run_mode(self, choice):
        """Run the selected demo mode"""
        if choice == '0':
            print("👋 Goodbye! Good luck with your presentation!")
            return False
            
        if choice not in self.modes:
            print("❌ Invalid choice. Please try again.")
            return True
            
        mode = self.modes[choice]
        print(f"\n🚀 Starting {mode['name']}...")
        print(f"📝 {mode['description']}")
        print("\n" + "="*40)
        print("PRESENTATION TIPS:")
        
        if choice == '1':
            print("• Show off the beautiful animations and gradients")
            print("• Highlight the modern card design")
            print("• Demonstrate the glowing selection effects")
            print("• Point out the real-time camera feed integration")
            
        elif choice == '2':
            print("• Wait for face detection to trigger")
            print("• Explain the automatic activation")
            print("• Show how it works hands-free")
            
        elif choice == '3':
            print("• Press SPACE to activate camera")
            print("• Show gestures working over live video")
            print("• Demonstrate the AR overlay effect")
            
        elif choice == '4':
            print("• Make sure pyramid is positioned correctly")
            print("• Show 4-sided hologram effect")
            print("• Let audience view from different angles")
            
        elif choice == '5':
            print("• Practice each gesture clearly")
            print("• Hold gestures for 2-3 seconds")
            print("• Perfect your timing and positioning")
            
        elif choice == '6':
            print("• Press SPACE to activate gestures")
            print("• Use keyboard backup if needed")
            print("• Show order management features")
        
        print("="*40)
        print("Press CTRL+C in the terminal to return to this menu")
        print("Starting in 3 seconds...")
        
        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        try:
            subprocess.run([sys.executable, mode['script']], cwd='.')
        except KeyboardInterrupt:
            print(f"\n↩️  Returned from {mode['name']}")
        except Exception as e:
            print(f"❌ Error running {mode['name']}: {e}")
            
        return True
        
    def start(self):
        """Start the presentation controller"""
        print("🎭 Welcome to your AI Dining Presentation!")
        print("This controller helps you switch between demo modes easily.")
        
        while True:
            self.show_menu()
            choice = input("Enter your choice (0-6): ").strip()
            
            if not self.run_mode(choice):
                break

def main():
    controller = PresentationController()
    controller.start()

if __name__ == "__main__":
    main()
