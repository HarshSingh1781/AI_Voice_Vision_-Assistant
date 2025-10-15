from tkinter import Tk, Frame, Button, Label, Text, Scrollbar, END, Menu, StringVar, Toplevel, Entry
from tkinter import ttk
import tkinter.messagebox as messagebox
import tkinter.filedialog as filedialog
try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    cv2 = None

from threading import Thread
import os
import sys
from datetime import datetime
from pathlib import Path
import webbrowser

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

try:
    from voice.recognition import VoiceRecognition
    from voice.synthesis import TextToSpeech, OfflineTextToSpeech
    from vision.computer_vision import ComputerVisionAssistant
    from os_controls.controls import OSControls
except ImportError as e:
    print(f"Warning: Some modules could not be imported: {e}")
    VoiceRecognition = None
    OfflineTextToSpeech = None
    TextToSpeech = None
    ComputerVisionAssistant = None
    OSControls = None

# Import enhanced intelligence
try:
    from intelligence import EnhancedIntelligence
    HAS_ENHANCED_AI = True
except ImportError:
    HAS_ENHANCED_AI = False
    print("Enhanced Intelligence not available")


class EnhancedSmartAssistantGUI:
    def __init__(self, master, voice_recognition=None, voice_synthesis=None, 
                 computer_vision=None, os_controls=None, google_api_key=None, google_cse_id=None):
        self.master = master
        self.master.title("Smart AI Assistant - Enhanced Edition")
        self.master.geometry("1200x850")
        self.master.configure(bg="#1a1a2e")
        
        # Component references
        self.voice_recognition = voice_recognition
        self.voice_synthesis = voice_synthesis
        self.computer_vision = computer_vision
        self.os_controls = os_controls
        
        # Enhanced AI Intelligence
        if HAS_ENHANCED_AI:
            try:
                self.ai = EnhancedIntelligence(
                    callback=self.ai_status_callback,
                    google_api_key=google_api_key,
                    google_cse_id=google_cse_id
                )
                self.has_ai = True
            except:
                self.ai = None
                self.has_ai = False
        else:
            self.ai = None
            self.has_ai = False
        
        # State variables
        self.camera_running = False
        self.voice_listening = False
        self.vision_enabled = False
        self.search_results = []
        
        # Camera window reference
        self.camera_window = None
        self.camera_label = None
        
        # Create menu bar
        self.create_menu()
        
        # Main container
        self.main_frame = Frame(self.master, bg="#16213e")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Header section
        self.create_header()
        
        # Status section
        self.create_status_section()
        
        # Split view
        self.create_split_view()
        
        # Control buttons
        self.create_control_panel()
        
        # Footer
        self.create_footer()
        
        # Initialize components
        if not self.voice_recognition:
            self.setup_voice_recognition()
        
        if not self.voice_synthesis:
            self.setup_voice_synthesis()
        
        if not self.computer_vision:
            self.setup_computer_vision()
        
        # Welcome message
        self.display_welcome()
        
        # Shortcuts
        self.setup_shortcuts()

    def create_menu(self):
        """Create menu bar"""
        menubar = Menu(self.master, bg="#16213e", fg="white")
        self.master.config(menu=menubar)
        
        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Clear Console", command=self.clear_console)
        file_menu.add_command(label="Save Log", command=self.save_log)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Voice menu
        voice_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Voice", menu=voice_menu)
        voice_menu.add_command(label="Start Continuous", command=self.start_voice_recognition)
        voice_menu.add_command(label="Listen Once", command=self.listen_single_command)
        voice_menu.add_command(label="Stop", command=self.stop_voice_recognition)
        
        # Vision menu
        vision_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Vision", menu=vision_menu)
        vision_menu.add_command(label="📷 Start Camera", command=self.start_camera_feed)
        vision_menu.add_command(label="⏹️ Stop Camera", command=self.stop_camera_feed)
        vision_menu.add_separator()
        vision_menu.add_command(label="📸 Capture Image", command=self.capture_image)
        vision_menu.add_command(label="👁️ Toggle Vision", command=self.toggle_vision)
        vision_menu.add_command(label="🔊 Toggle Announcements", command=self.toggle_announcements)
        vision_menu.add_separator()
        vision_menu.add_command(label="📊 Vision Statistics", command=self.show_vision_stats)
        vision_menu.add_command(label="🔍 OCR Test", command=self.test_ocr)
        
        # Help menu
        help_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def create_header(self):
        """Create header"""
        header_frame = Frame(self.main_frame, bg="#16213e")
        header_frame.pack(pady=15)
        
        title = Label(header_frame, text="🤖 Smart AI Assistant",
                     font=("Segoe UI", 28, "bold"), bg="#16213e", fg="#00d4ff")
        title.pack()
        
        subtitle = Label(header_frame, text="Voice • Vision • AI Intelligence",
                        font=("Segoe UI", 11), bg="#16213e", fg="#7c8db0")
        subtitle.pack()
        
        # Show CV features if available
        if self.computer_vision:
            cv_features = []
            if hasattr(self.computer_vision, 'use_yolo') and self.computer_vision.use_yolo:
                cv_features.append("YOLO")
            elif hasattr(self.computer_vision, 'object_detector') and self.computer_vision.object_detector:
                cv_features.append("MobileNet-SSD")
            if hasattr(self.computer_vision, 'tts_available') and self.computer_vision.tts_available:
                cv_features.append("TTS")
            if hasattr(self.computer_vision, 'ocr_available') and self.computer_vision.ocr_available:
                cv_features.append("OCR")
            
            if cv_features:
                Label(header_frame, text=f"✓ Vision: {', '.join(cv_features)}", 
                      font=("Segoe UI", 9, "italic"), bg="#16213e", fg="#2ecc71").pack()

    def create_status_section(self):
        """Create status indicators"""
        status_frame = Frame(self.main_frame, bg="#16213e")
        status_frame.pack(pady=10)
        
        # Voice status
        voice_container = Frame(status_frame, bg="#0f3460", relief="solid", borderwidth=1)
        voice_container.grid(row=0, column=0, padx=8, pady=5, ipadx=10, ipady=5)
        Label(voice_container, text="🎤 Voice:", font=("Segoe UI", 9, "bold"), 
              bg="#0f3460", fg="#95a5a6").pack(side="left", padx=5)
        self.voice_status_var = StringVar(value="Ready")
        self.voice_status = Label(voice_container, textvariable=self.voice_status_var,
                                 font=("Segoe UI", 9), bg="#0f3460", fg="#2ecc71")
        self.voice_status.pack(side="left", padx=5)
        
        # Camera status
        camera_container = Frame(status_frame, bg="#0f3460", relief="solid", borderwidth=1)
        camera_container.grid(row=0, column=1, padx=8, pady=5, ipadx=10, ipady=5)
        Label(camera_container, text="📷 Camera:", font=("Segoe UI", 9, "bold"), 
              bg="#0f3460", fg="#95a5a6").pack(side="left", padx=5)
        self.camera_status_var = StringVar(value="Off")
        self.camera_status = Label(camera_container, textvariable=self.camera_status_var,
                                   font=("Segoe UI", 9), bg="#0f3460", fg="#7f8c8d")
        self.camera_status.pack(side="left", padx=5)
        
        # Vision status
        vision_container = Frame(status_frame, bg="#0f3460", relief="solid", borderwidth=1)
        vision_container.grid(row=0, column=2, padx=8, pady=5, ipadx=10, ipady=5)
        Label(vision_container, text="👁️ Vision:", font=("Segoe UI", 9, "bold"), 
              bg="#0f3460", fg="#95a5a6").pack(side="left", padx=5)
        self.vision_status_var = StringVar(value="Off")
        self.vision_status = Label(vision_container, textvariable=self.vision_status_var,
                                   font=("Segoe UI", 9), bg="#0f3460", fg="#7f8c8d")
        self.vision_status.pack(side="left", padx=5)
        
        # AI status
        ai_container = Frame(status_frame, bg="#0f3460", relief="solid", borderwidth=1)
        ai_container.grid(row=0, column=3, padx=8, pady=5, ipadx=10, ipady=5)
        Label(ai_container, text="🧠 AI:", font=("Segoe UI", 9, "bold"), 
              bg="#0f3460", fg="#95a5a6").pack(side="left", padx=5)
        self.ai_status_var = StringVar(value="Active" if self.has_ai else "Offline")
        self.ai_status = Label(ai_container, textvariable=self.ai_status_var,
                              font=("Segoe UI", 9), bg="#0f3460", 
                              fg="#2ecc71" if self.has_ai else "#7f8c8d")
        self.ai_status.pack(side="left", padx=5)

    def create_split_view(self):
        """Create console and results view"""
        split_container = Frame(self.main_frame, bg="#16213e")
        split_container.pack(pady=10, fill="both", expand=True)
        
        # Console
        left_frame = Frame(split_container, bg="#16213e")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        Label(left_frame, text="📝 Console", font=("Segoe UI", 12, "bold"),
              bg="#16213e", fg="#00d4ff").pack(anchor="w", padx=5, pady=5)
        
        text_container = Frame(left_frame, bg="#0f1419")
        text_container.pack(fill="both", expand=True)
        
        scrollbar = Scrollbar(text_container)
        scrollbar.pack(side="right", fill="y")
        
        self.text_area = Text(text_container, height=20, font=("Consolas", 10),
                             bg="#0f1419", fg="#e6e6e6", insertbackground="#00d4ff",
                             relief="flat", yscrollcommand=scrollbar.set, wrap="word",
                             padx=10, pady=10)
        self.text_area.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.text_area.yview)
        
        # Tags
        self.text_area.tag_config("info", foreground="#3498db")
        self.text_area.tag_config("success", foreground="#2ecc71")
        self.text_area.tag_config("error", foreground="#e74c3c")
        self.text_area.tag_config("warning", foreground="#f39c12")
        self.text_area.tag_config("command", foreground="#e67e22", font=("Consolas", 10, "bold"))
        self.text_area.tag_config("vision", foreground="#1abc9c")
        
        # Results panel
        right_frame = Frame(split_container, bg="#16213e", width=350)
        right_frame.pack(side="right", fill="both", padx=(5, 0))
        right_frame.pack_propagate(False)
        
        Label(right_frame, text="🔍 Vision Results", font=("Segoe UI", 12, "bold"),
              bg="#16213e", fg="#00d4ff").pack(anchor="w", padx=5, pady=5)
        
        results_container = Frame(right_frame, bg="#0f1419")
        results_container.pack(fill="both", expand=True)
        
        results_scrollbar = Scrollbar(results_container)
        results_scrollbar.pack(side="right", fill="y")
        
        self.results_area = Text(results_container, font=("Segoe UI", 9),
                                bg="#0f1419", fg="#e6e6e6", relief="flat",
                                yscrollcommand=results_scrollbar.set, wrap="word",
                                padx=10, pady=10)
        self.results_area.pack(side="left", fill="both", expand=True)
        results_scrollbar.config(command=self.results_area.yview)
        
        self.results_area.tag_config("title", foreground="#00d4ff", font=("Segoe UI", 10, "bold"))
        self.results_area.tag_config("data", foreground="#2ecc71")
        self.results_area.tag_config("category", foreground="#e67e22")

    def create_control_panel(self):
        """Create control buttons"""
        control_frame = Frame(self.main_frame, bg="#16213e")
        control_frame.pack(pady=15)
        
        btn_style = {"font": ("Segoe UI", 10, "bold"), "relief": "flat",
                    "borderwidth": 0, "padx": 20, "pady": 12, "cursor": "hand2"}
        
        # Voice controls
        voice_frame = Frame(control_frame, bg="#16213e")
        voice_frame.pack(pady=5)
        
        self.start_voice_btn = Button(voice_frame, text="🎤 Start Voice",
                                      command=self.start_voice_recognition,
                                      bg="#3498db", fg="white", **btn_style)
        self.start_voice_btn.grid(row=0, column=0, padx=5)
        
        self.stop_voice_btn = Button(voice_frame, text="⏹️ Stop Voice",
                                     command=self.stop_voice_recognition,
                                     bg="#e74c3c", fg="white", state="disabled", **btn_style)
        self.stop_voice_btn.grid(row=0, column=1, padx=5)
        
        self.listen_once_btn = Button(voice_frame, text="🎙️ Listen Once",
                                      command=self.listen_single_command,
                                      bg="#9b59b6", fg="white", **btn_style)
        self.listen_once_btn.grid(row=0, column=2, padx=5)
        
        # Camera controls
        camera_frame = Frame(control_frame, bg="#16213e")
        camera_frame.pack(pady=5)
        
        self.camera_btn = Button(camera_frame, text="📷 Start Camera",
                                command=self.start_camera_feed,
                                bg="#2ecc71", fg="white", **btn_style)
        self.camera_btn.grid(row=0, column=0, padx=5)
        
        self.vision_btn = Button(camera_frame, text="👁️ Enable Vision",
                                command=self.toggle_vision,
                                bg="#1abc9c", fg="white", **btn_style)
        self.vision_btn.grid(row=0, column=1, padx=5)
        
        self.clear_btn = Button(camera_frame, text="🗑️ Clear",
                               command=self.clear_console,
                               bg="#95a5a6", fg="white", **btn_style)
        self.clear_btn.grid(row=0, column=2, padx=5)

    def create_footer(self):
        """Create footer"""
        footer_frame = Frame(self.main_frame, bg="#0f3460", relief="solid", borderwidth=1)
        footer_frame.pack(side="bottom", fill="x", pady=10, ipady=5)
        
        self.stats_label = Label(footer_frame, text="🟢 Ready | Commands: 0 | Uptime: 0s",
                                font=("Segoe UI", 9), bg="#0f3460", fg="#ecf0f1")
        self.stats_label.pack()
        
        self.start_time = datetime.now()
        self.command_count = 0
        self.ai_query_count = 0
        self.update_stats()

    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.master.bind('<Control-l>', lambda e: self.listen_single_command())
        self.master.bind('<Control-s>', lambda e: self.start_voice_recognition())
        self.master.bind('<Control-q>', lambda e: self.stop_voice_recognition())
        self.master.bind('<Control-c>', lambda e: self.start_camera_feed())
        self.master.bind('<Control-p>', lambda e: self.capture_image())

    # ============ INITIALIZATION METHODS ============
    
    def setup_voice_recognition(self):
        """Initialize voice recognition"""
        if VoiceRecognition:
            try:
                self.voice_recognition = VoiceRecognition(callback=self.voice_status_callback)
                self.log_message("✓ Voice Recognition initialized", "success")
            except Exception as e:
                self.log_message(f"✗ Voice Recognition failed: {e}", "error")
        else:
            self.log_message("⚠ Voice Recognition module not available", "warning")

    def setup_voice_synthesis(self):
        """Initialize voice synthesis"""
        if OfflineTextToSpeech:
            try:
                self.voice_synthesis = OfflineTextToSpeech()
                if hasattr(self.voice_synthesis, 'available') and self.voice_synthesis.available:
                    self.log_message("✓ Voice Synthesis initialized", "success")
            except Exception as e:
                self.log_message(f"⚠ Voice Synthesis: {e}", "warning")

    def setup_computer_vision(self):
        """Initialize computer vision with GUI callback"""
        if ComputerVisionAssistant:
            try:
                self.computer_vision = ComputerVisionAssistant(callback=self.vision_status_callback)
                self.log_message("✓ Computer Vision initialized", "success")
                
                # Log available features
                if hasattr(self.computer_vision, 'use_yolo') and self.computer_vision.use_yolo:
                    self.log_message("  → Using YOLO for object detection", "vision")
                elif hasattr(self.computer_vision, 'object_detector') and self.computer_vision.object_detector:
                    self.log_message("  → Using MobileNet-SSD for object detection", "vision")
                
                if hasattr(self.computer_vision, 'tts_available') and self.computer_vision.tts_available:
                    self.log_message("  → Voice announcements available", "vision")
                
                if hasattr(self.computer_vision, 'ocr_available') and self.computer_vision.ocr_available:
                    self.log_message("  → OCR (text recognition) available", "vision")
                    
            except Exception as e:
                self.log_message(f"✗ Computer Vision failed: {e}", "error")
                self.computer_vision = None
        else:
            self.log_message("⚠ ComputerVisionAssistant module not available", "warning")

    # ============ CALLBACK METHODS ============
    
    def ai_status_callback(self, message, status_type):
        """AI status callback"""
        self.log_message(f"[AI] {message}", status_type)

    def voice_status_callback(self, message, status_type):
        """Voice status callback"""
        self.log_message(message, status_type)
        
        if "listening" in message.lower():
            self.voice_status_var.set("Listening...")
            self.voice_status.config(fg="#9b59b6")
        elif "processing" in message.lower():
            self.voice_status_var.set("Processing...")
            self.voice_status.config(fg="#1abc9c")
        else:
            self.voice_status_var.set("Ready")
            self.voice_status.config(fg="#2ecc71")

    def vision_status_callback(self, message, status_type):
        """Vision status callback - shows in console and updates results"""
        self.log_message(f"[Vision] {message}", "vision")

    def log_message(self, message, tag="info"):
        """Log message to console"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.text_area.insert(END, f"[{timestamp}] {message}\n", tag)
        self.text_area.see(END)

    # ============ VOICE CONTROL METHODS ============
    
    def start_voice_recognition(self):
        """Start voice recognition"""
        if not self.voice_recognition:
            self.log_message("✗ Voice Recognition not initialized", "error")
            return
        
        if self.voice_listening:
            return
        
        self.voice_listening = True
        self.start_voice_btn.config(state="disabled")
        self.stop_voice_btn.config(state="normal")
        self.listen_once_btn.config(state="disabled")
        
        self.voice_status_var.set("Listening...")
        self.voice_status.config(fg="#9b59b6")
        
        self.log_message("=" * 70, "info")
        self.log_message("🎤 Voice Recognition started", "success")
        self.log_message("=" * 70, "info")
        
        self.voice_recognition.start_background_listening(command_handler=self.handle_voice_command)

    def stop_voice_recognition(self):
        """Stop voice recognition"""
        if self.voice_recognition and self.voice_listening:
            self.voice_recognition.stop_listening()
            self.voice_listening = False
            self.start_voice_btn.config(state="normal")
            self.stop_voice_btn.config(state="disabled")
            self.listen_once_btn.config(state="normal")
            
            self.voice_status_var.set("Ready")
            self.voice_status.config(fg="#2ecc71")
            self.log_message("⏹️ Voice Recognition stopped", "warning")

    def listen_single_command(self):
        """Listen for single command"""
        if not self.voice_recognition:
            self.log_message("✗ Voice Recognition not initialized", "error")
            return
        
        self.log_message("🎙️ Listening...", "info")
        self.listen_once_btn.config(state="disabled")
        
        def listen_thread():
            command = self.voice_recognition.listen_and_recognize(timeout=10, phrase_time_limit=15)
            if command:
                self.handle_voice_command(command)
            else:
                self.log_message("⚠ No command recognized", "warning")
            self.listen_once_btn.config(state="normal")
        
        Thread(target=listen_thread, daemon=True).start()

    def handle_voice_command(self, command):
        """Handle voice command"""
        self.command_count += 1
        self.log_message(f"🎤 You said: {command}", "command")
        
        cmd_lower = command.lower()
        
        # Handle camera commands
        if "camera" in cmd_lower or "start camera" in cmd_lower:
            self.start_camera_feed()
            return
        
        if "stop camera" in cmd_lower:
            self.stop_camera_feed()
            return
        
        if "vision" in cmd_lower or "enable vision" in cmd_lower:
            self.toggle_vision()
            return
        
        if "capture" in cmd_lower or "take picture" in cmd_lower:
            self.capture_image()
            return
        
        # Process with AI or basic command
        if self.has_ai:
            self.ai_query_count += 1
            try:
                response = self.ai.respond_to_query(command)
                self.log_message(f"💬 AI: {response}", "success")
                
                if self.voice_synthesis and hasattr(self.voice_synthesis, 'speak'):
                    speech = response[:200] if len(response) > 200 else response
                    self.voice_synthesis.speak(speech, blocking=False)
            except:
                self.process_basic_command(command)
        else:
            self.process_basic_command(command)

    def process_basic_command(self, command):
        """Basic command processing"""
        cmd = command.lower()
        
        if any(w in cmd for w in ["hello", "hi", "hey"]):
            response = "Hello! How can I help you?"
            self.log_message(response, "success")
            if self.voice_synthesis and hasattr(self.voice_synthesis, 'speak'):
                self.voice_synthesis.speak(response, blocking=False)
        
        elif "time" in cmd:
            time_str = datetime.now().strftime("%I:%M %p")
            response = f"The time is {time_str}"
            self.log_message(response, "success")
            if self.voice_synthesis and hasattr(self.voice_synthesis, 'speak'):
                self.voice_synthesis.speak(response, blocking=False)
        
        else:
            self.log_message("⚠ Unknown command", "warning")

    # ============ CAMERA & VISION METHODS - PROPERLY INTEGRATED ============
    
    def start_camera_feed(self):
        """Start camera with ComputerVisionAssistant"""
        if self.camera_running:
            self.log_message("⚠ Camera already running", "warning")
            return
        
        if not self.computer_vision:
            if not HAS_CV2:
                self.log_message("✗ OpenCV not installed", "error")
                messagebox.showerror("Error", "OpenCV not installed. Install: pip install opencv-python")
                return
            self.log_message("⚠ Using basic camera (ComputerVisionAssistant not available)", "warning")
            self._start_basic_camera()
            return
        
        self.camera_running = True
        self.camera_status_var.set("On")
        self.camera_status.config(fg="#2ecc71")
        self.camera_btn.config(state="disabled", text="📷 Running")
        
        self.log_message("=" * 70, "info")
        self.log_message("✓ Starting Advanced Camera with Object Detection", "success")
        self.log_message("  Controls: 'q'=quit, 'a'=toggle announcements, 'c'=capture, 's'=stats", "info")
        self.log_message("=" * 70, "info")
        
        # Start camera in background thread using ComputerVisionAssistant
        Thread(target=self._run_vision_camera, daemon=True).start()

    def _run_vision_camera(self):
        """Run camera with full ComputerVisionAssistant features"""
        try:
            # Use the advanced camera from ComputerVisionAssistant
            self.computer_vision.start_camera(
                announce_detections=self.vision_enabled,
                camera_index=0,
                resolution=(640, 480)
            )
        except Exception as e:
            self.log_message(f"✗ Camera error: {e}", "error")
        finally:
            self.camera_running = False
            self.camera_status_var.set("Off")
            self.camera_status.config(fg="#7f8c8d")
            self.camera_btn.config(state="normal", text="📷 Start Camera")
            self.log_message("⏹️ Camera stopped", "warning")

    def _start_basic_camera(self):
        """Basic camera fallback"""
        self.camera_running = True
        self.camera_status_var.set("On")
        self.camera_status.config(fg="#2ecc71")
        self.camera_btn.config(state="disabled", text="📷 Running")
        
        self.log_message("✓ Basic camera started (press 'q' to quit)", "success")
        Thread(target=self._run_basic_camera, daemon=True).start()

    def _run_basic_camera(self):
        """Basic camera thread"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self.log_message("✗ Cannot access camera", "error")
                return
            
            while self.camera_running:
                ret, frame = cap.read()
                if not ret:
                    break
                
                cv2.putText(frame,
                            "Smart Assistant Camera", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, "Press 'q' to quit", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                
                cv2.imshow("Camera", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
        except Exception as e:
            self.log_message(f"✗ Camera error: {e}", "error")
        finally:
            self.camera_running = False
            self.camera_status_var.set("Off")
            self.camera_status.config(fg="#7f8c8d")
            self.camera_btn.config(state="normal", text="📷 Start Camera")

    def stop_camera_feed(self):
        """Stop camera feed"""
        if self.camera_running:
            self.camera_running = False
            if self.computer_vision and hasattr(self.computer_vision, 'stop_camera'):
                self.computer_vision.stop_camera()
            self.log_message("⏹️ Stopping camera...", "info")

    def toggle_vision(self):
        """Toggle vision processing and announcements"""
        self.vision_enabled = not self.vision_enabled
        status = "Enabled" if self.vision_enabled else "Disabled"
        color = "#2ecc71" if self.vision_enabled else "#7f8c8d"
        
        self.vision_status_var.set(status)
        self.vision_status.config(fg=color)
        self.vision_btn.config(text=f"👁️ {'Disable' if self.vision_enabled else 'Enable'} Vision")
        
        self.log_message(f"👁️ Vision Processing: {status}", "success" if self.vision_enabled else "warning")
        
        # Update announcements if camera is running
        if self.computer_vision and hasattr(self.computer_vision, 'camera_active'):
            if self.computer_vision.camera_active:
                self.log_message(f"🔊 Voice announcements: {'ON' if self.vision_enabled else 'OFF'}", "info")

    def toggle_announcements(self):
        """Toggle voice announcements"""
        self.vision_enabled = not self.vision_enabled
        self.log_message(f"🔊 Announcements: {'ON' if self.vision_enabled else 'OFF'}", "info")

    def capture_image(self):
        """Capture image from camera"""
        if not self.camera_running:
            self.log_message("⚠ Camera not running. Start camera first.", "warning")
            messagebox.showwarning("Camera Not Running", "Please start the camera first")
            return
        
        self.log_message("📸 Image capture requested", "info")
        
        # If using ComputerVisionAssistant, it handles capture automatically
        # when 'c' key is pressed in the camera window

    def show_vision_stats(self):
        """Show vision statistics"""
        if not self.computer_vision:
            messagebox.showinfo("Vision Stats", "Computer Vision not available")
            return
        
        # Get stats from ComputerVisionAssistant
        self.results_area.delete(1.0, END)
        self.results_area.insert(END, "📊 Computer Vision Statistics\n\n", "title")
        
        if hasattr(self.computer_vision, 'stats'):
            stats = self.computer_vision.stats
            self.results_area.insert(END, f"Total Frames: {stats.get('total_frames', 0)}\n", "data")
            self.results_area.insert(END, f"Total Detections: {stats.get('total_detections', 0)}\n", "data")
            
            if hasattr(self.computer_vision, 'fps_history') and self.computer_vision.fps_history:
                avg_fps = sum(self.computer_vision.fps_history) / len(self.computer_vision.fps_history)
                self.results_area.insert(END, f"Average FPS: {avg_fps:.2f}\n", "data")
        
        if hasattr(self.computer_vision, 'use_yolo'):
            model = "YOLO" if self.computer_vision.use_yolo else "MobileNet-SSD"
            self.results_area.insert(END, f"\nDetection Model: {model}\n", "category")
        
        if hasattr(self.computer_vision, 'tts_available'):
            self.results_area.insert(END, f"TTS Available: {'Yes' if self.computer_vision.tts_available else 'No'}\n", "data")
        
        if hasattr(self.computer_vision, 'ocr_available'):
            self.results_area.insert(END, f"OCR Available: {'Yes' if self.computer_vision.ocr_available else 'No'}\n", "data")
        
        self.log_message("📊 Vision statistics displayed", "info")

    def test_ocr(self):
        """Test OCR functionality"""
        if not self.computer_vision:
            messagebox.showinfo("OCR Test", "Computer Vision not available")
            return
        
        if not hasattr(self.computer_vision, 'ocr_available') or not self.computer_vision.ocr_available:
            messagebox.showinfo("OCR Test", "OCR not available. Install pytesseract:\npip install pytesseract")
            return
        
        if not self.camera_running:
            messagebox.showinfo("OCR Test", "Please start the camera first to test OCR")
            return
        
        self.log_message("🔍 OCR test mode - text detection will be attempted on camera feed", "info")

    # ============ UTILITY METHODS ============

    def clear_console(self):
        """Clear console"""
        self.text_area.delete(1.0, END)
        self.results_area.delete(1.0, END)
        self.log_message("🗑️ Console cleared", "info")

    def save_log(self):
        """Save log to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"assistant_log_{timestamp}.txt"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.text_area.get(1.0, END))
                self.log_message(f"✓ Log saved: {filename}", "success")
                messagebox.showinfo("Success", f"Log saved successfully!\n{filename}")
        except Exception as e:
            self.log_message(f"✗ Save failed: {e}", "error")
            messagebox.showerror("Error", f"Failed to save log:\n{e}")

    def show_about(self):
        """Show about dialog"""
        about_text = """🤖 Smart AI Assistant v2.0

Features:
- Voice Recognition & Synthesis
- Computer Vision (YOLO/MobileNet-SSD)
- Face & Object Detection
- OCR Text Recognition
- Voice Announcements
- AI Intelligence Integration

Developed with Python & Tkinter"""
        messagebox.showinfo("About", about_text)

    def display_welcome(self):
        """Display welcome message"""
        welcome = """
╔══════════════════════════════════════════════════════════╗
║       🤖 SMART AI ASSISTANT v2.0 - ENHANCED 🚀           ║
╚══════════════════════════════════════════════════════════╝

🎤 Voice Control: Natural language commands
📷 Computer Vision: Real-time object & face detection
🧠 AI Intelligence: Smart responses
👁️ Advanced Features: YOLO/MobileNet-SSD, OCR, TTS

💡 Quick Start:
   • Click "Start Voice" for continuous listening
   • Click "Start Camera" for vision processing
   • Use "Enable Vision" for announcements
   • Press 'q' in camera to quit

⌨️ Keyboard Shortcuts:
   • Ctrl+L: Listen once
   • Ctrl+S: Start voice
   • Ctrl+C: Start camera
   • Ctrl+P: Capture image

🎯 Camera Controls (when camera is open):
   • 'q': Quit camera
   • 'a': Toggle announcements
   • 'c': Capture image
   • 's': Show statistics

Ready to assist with advanced vision capabilities!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        self.text_area.insert(END, welcome, "info")

    def update_stats(self):
        """Update footer statistics"""
        try:
            uptime = int((datetime.now() - self.start_time).total_seconds())
            hours = uptime // 3600
            minutes = (uptime % 3600) // 60
            seconds = uptime % 60
            
            if hours > 0:
                uptime_str = f"{hours}h {minutes}m"
            elif minutes > 0:
                uptime_str = f"{minutes}m {seconds}s"
            else:
                uptime_str = f"{seconds}s"
            
            icon = "🟢" if self.voice_listening or self.camera_running else "🟡"
            stats = f"{icon} Active | Commands: {self.command_count} | Uptime: {uptime_str}"
            
            if self.has_ai:
                stats += f" | AI Queries: {self.ai_query_count}"
            
            self.stats_label.config(text=stats)
        except:
            pass
        
        self.master.after(1000, self.update_stats)

    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Quit Smart AI Assistant?"):
            # Stop all running processes
            self.stop_voice_recognition()
            self.stop_camera_feed()
            
            self.log_message("👋 Shutting down...", "warning")
            self.master.destroy()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Smart AI Assistant with Enhanced Computer Vision')
    parser.add_argument('--google-api-key', help='Google API Key')
    parser.add_argument('--google-cse-id', help='Google Custom Search Engine ID')
    args = parser.parse_args()
    
    google_api_key = args.google_api_key or os.environ.get('GOOGLE_API_KEY')
    google_cse_id = args.google_cse_id or os.environ.get('GOOGLE_CSE_ID')
    
    root = Tk()
    app = EnhancedSmartAssistantGUI(
        root, 
        google_api_key=google_api_key, 
        google_cse_id=google_cse_id
    )
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()