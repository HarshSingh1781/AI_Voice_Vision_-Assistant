from tkinter import Tk, Frame, Button, Label, Text, PhotoImage, Scrollbar, END
try:
    import cv2
except ImportError:
    cv2 = None
from threading import Thread
import os
import sys

# Add parent directory to path to import voice recognition
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from voice.recognition import VoiceRecognition

class SmartAssistantGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Smart AI Voice + Vision Assistant")
        self.master.geometry("900x700")
        self.master.configure(bg="#f0f0f0")
        
        # State variables
        self.camera_running = False
        self.voice_listening = False
        self.voice_recognition = None

        # Main container frame
        self.main_frame = Frame(self.master, bg="#f0f0f0")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        self.label = Label(
            self.main_frame, 
            text="🤖 Smart AI Assistant", 
            font=("Helvetica", 20, "bold"),
            bg="#f0f0f0",
            fg="#2c3e50"
        )
        self.label.pack(pady=10)

        # Status indicator
        self.status_label = Label(
            self.main_frame,
            text="● Status: Ready",
            font=("Helvetica", 12),
            bg="#f0f0f0",
            fg="#27ae60"
        )
        self.status_label.pack(pady=5)

        # Text area frame with scrollbar
        text_frame = Frame(self.main_frame, bg="#f0f0f0")
        text_frame.pack(pady=10, fill="both", expand=True)

        scrollbar = Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        self.text_area = Text(
            text_frame,
            height=15,
            width=70,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#2c3e50",
            relief="solid",
            borderwidth=1,
            yscrollcommand=scrollbar.set,
            wrap="word"
        )
        self.text_area.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.text_area.yview)

        # Configure text tags for colored output
        self.text_area.tag_config("info", foreground="#3498db")
        self.text_area.tag_config("success", foreground="#27ae60")
        self.text_area.tag_config("error", foreground="#e74c3c")
        self.text_area.tag_config("warning", foreground="#f39c12")
        self.text_area.tag_config("listening", foreground="#9b59b6")
        self.text_area.tag_config("processing", foreground="#16a085")

        # Button frame
        button_frame = Frame(self.main_frame, bg="#f0f0f0")
        button_frame.pack(pady=10)

        # Voice recognition buttons
        self.start_voice_button = Button(
            button_frame,
            text="🎤 Start Voice Recognition",
            command=self.start_voice_recognition,
            font=("Helvetica", 11),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            activeforeground="white",
            relief="raised",
            borderwidth=2,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.start_voice_button.grid(row=0, column=0, padx=5, pady=5)

        self.stop_voice_button = Button(
            button_frame,
            text="🛑 Stop Voice Recognition",
            command=self.stop_voice_recognition,
            font=("Helvetica", 11),
            bg="#e74c3c",
            fg="white",
            activebackground="#c0392b",
            activeforeground="white",
            relief="raised",
            borderwidth=2,
            padx=15,
            pady=8,
            cursor="hand2",
            state="disabled"
        )
        self.stop_voice_button.grid(row=0, column=1, padx=5, pady=5)

        # Single command button
        self.single_command_button = Button(
            button_frame,
            text="🎯 Listen Once",
            command=self.listen_single_command,
            font=("Helvetica", 11),
            bg="#9b59b6",
            fg="white",
            activebackground="#8e44ad",
            activeforeground="white",
            relief="raised",
            borderwidth=2,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.single_command_button.grid(row=0, column=2, padx=5, pady=5)

        # Camera button
        self.camera_button = Button(
            button_frame,
            text="📷 Start Camera Feed",
            command=self.start_camera_feed,
            font=("Helvetica", 11),
            bg="#27ae60",
            fg="white",
            activebackground="#229954",
            activeforeground="white",
            relief="raised",
            borderwidth=2,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.camera_button.grid(row=1, column=0, padx=5, pady=5, columnspan=3)

        # Clear button
        self.clear_button = Button(
            button_frame,
            text="🗑️ Clear Console",
            command=self.clear_console,
            font=("Helvetica", 10),
            bg="#95a5a6",
            fg="white",
            activebackground="#7f8c8d",
            activeforeground="white",
            relief="raised",
            borderwidth=1,
            padx=10,
            pady=5,
            cursor="hand2"
        )
        self.clear_button.grid(row=2, column=0, padx=5, pady=5, columnspan=3)

        # Avatar image
        avatar_path = os.path.join(os.path.dirname(__file__), "avatar.png")
        if os.path.exists(avatar_path):
            try:
                self.avatar_image = PhotoImage(file=avatar_path)
                # Resize if too large
                self.avatar_label = Label(self.main_frame, image=self.avatar_image, bg="#f0f0f0")
                self.avatar_label.image = self.avatar_image
                self.avatar_label.pack(pady=10)
            except Exception as e:
                self.log_message(f"Error loading avatar: {e}", "error")
        
        # Initialize voice recognition
        self.setup_voice_recognition()
        
        # Welcome message
        self.log_message("=" * 60, "info")
        self.log_message("Welcome to Smart AI Assistant! 🤖", "success")
        self.log_message("Click 'Start Voice Recognition' for continuous listening", "info")
        self.log_message("Click 'Listen Once' for single command", "info")
        self.log_message("Say 'stop listening' to stop continuous mode", "warning")
        self.log_message("=" * 60, "info")

    def setup_voice_recognition(self):
        """Initialize voice recognition with GUI callback"""
        try:
            self.voice_recognition = VoiceRecognition(callback=self.voice_status_callback)
            self.log_message("✓ Voice Recognition initialized successfully!", "success")
        except Exception as e:
            self.log_message(f"✗ Failed to initialize Voice Recognition: {e}", "error")

    def voice_status_callback(self, message, status_type):
        """Handle voice recognition status updates"""
        self.log_message(message, status_type)
        
        # Update status indicator
        status_colors = {
            "info": "#3498db",
            "success": "#27ae60",
            "error": "#e74c3c",
            "warning": "#f39c12",
            "listening": "#9b59b6",
            "processing": "#16a085"
        }
        
        color = status_colors.get(status_type, "#2c3e50")
        status_text = f"● Status: {message.split(':')[0] if ':' in message else message}"
        self.status_label.config(text=status_text, fg=color)

    def log_message(self, message, tag="info"):
        """Log message to text area with color coding"""
        self.text_area.insert(END, f"{message}\n", tag)
        self.text_area.see(END)  # Auto-scroll to bottom

    def handle_voice_command(self, command):
        """Process recognized voice commands"""
        self.log_message(f"📝 Processing command: '{command}'", "info")
        
        # Add your command processing logic here
        command_lower = command.lower()
        
        if "hello" in command_lower or "hi" in command_lower:
            self.log_message("👋 Hello! How can I assist you?", "success")
        elif "camera" in command_lower:
            self.log_message("📷 Starting camera feed...", "info")
            self.start_camera_feed()
        elif "time" in command_lower:
            from datetime import datetime
            current_time = datetime.now().strftime("%H:%M:%S")
            self.log_message(f"🕐 Current time is: {current_time}", "success")
        elif "date" in command_lower:
            from datetime import datetime
            current_date = datetime.now().strftime("%Y-%m-%d")
            self.log_message(f"📅 Today's date is: {current_date}", "success")
        else:
            self.log_message(f"💭 Command received: {command}", "info")

    def start_voice_recognition(self):
        """Start continuous voice recognition"""
        if not self.voice_recognition:
            self.log_message("✗ Voice Recognition not initialized!", "error")
            return
        
        if self.voice_listening:
            self.log_message("⚠ Voice Recognition is already running!", "warning")
            return
        
        self.voice_listening = True
        self.start_voice_button.config(state="disabled")
        self.stop_voice_button.config(state="normal")
        self.single_command_button.config(state="disabled")
        
        self.log_message("\n" + "=" * 60, "info")
        self.log_message("🎤 Starting Continuous Voice Recognition...", "listening")
        self.log_message("Say 'stop listening' to stop", "warning")
        self.log_message("=" * 60 + "\n", "info")
        
        # Start listening in background thread
        self.voice_recognition.start_background_listening(
            command_handler=self.handle_voice_command
        )

    def stop_voice_recognition(self):
        """Stop continuous voice recognition"""
        if self.voice_recognition and self.voice_listening:
            self.voice_recognition.stop_listening()
            self.voice_listening = False
            self.start_voice_button.config(state="normal")
            self.stop_voice_button.config(state="disabled")
            self.single_command_button.config(state="normal")
            self.log_message("\n🛑 Voice Recognition stopped by user\n", "warning")

    def listen_single_command(self):
        """Listen for a single command"""
        if not self.voice_recognition:
            self.log_message("✗ Voice Recognition not initialized!", "error")
            return
        
        self.log_message("\n" + "=" * 60, "info")
        self.log_message("🎯 Listening for single command...", "listening")
        self.log_message("=" * 60 + "\n", "info")
        
        # Disable button temporarily
        self.single_command_button.config(state="disabled")
        
        def listen_thread():
            command = self.voice_recognition.listen_and_recognize(timeout=10, phrase_time_limit=15)
            if command:
                self.handle_voice_command(command)
            self.single_command_button.config(state="normal")
        
        Thread(target=listen_thread, daemon=True).start()

    def start_camera_feed(self):
        """Start camera feed"""
        if self.camera_running:
            self.log_message("⚠ Camera is already running!", "warning")
            return
        
        if cv2 is None:
            self.log_message("✗ OpenCV (cv2) is not installed. Install: pip install opencv-python", "error")
            return
        
        self.camera_running = True
        self.camera_button.config(state="disabled", text="📷 Camera Running...")
        Thread(target=self.show_camera_feed, daemon=True).start()

    def show_camera_feed(self):
        """Display camera feed in separate window"""
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                self.log_message("✗ Cannot access camera. Please check connection.", "error")
                self.camera_running = False
                self.camera_button.config(state="normal", text="📷 Start Camera Feed")
                return
            
            self.log_message("✓ Camera feed started. Press 'q' in camera window to stop.", "success")
            
            while self.camera_running:
                ret, frame = cap.read()
                if not ret:
                    self.log_message("✗ Failed to read from camera.", "error")
                    break
                
                # Add text overlay
                cv2.putText(frame, "Press 'q' to quit", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow("Smart Assistant - Camera Feed", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            self.log_message("✓ Camera feed stopped.", "success")
            
        except Exception as e:
            self.log_message(f"✗ Camera error: {e}", "error")
        
        finally:
            self.camera_running = False
            self.camera_button.config(state="normal", text="📷 Start Camera Feed")

    def clear_console(self):
        """Clear the text area"""
        self.text_area.delete(1.0, END)
        self.log_message("🗑️ Console cleared\n", "info")


if __name__ == "__main__":
    root = Tk()
    app = SmartAssistantGUI(root)
    root.mainloop()