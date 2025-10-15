import os
import sys
import platform
import subprocess
import webbrowser
from datetime import datetime
import psutil
import sqlite3
from pathlib import Path

class OSControls:
    """System-wide OS controls and automation"""
    
    def __init__(self):
        """Initialize OS Controls"""
        self.system = platform.system()
        self.db_path = Path.home() / ".smart_assistant" / "assistant.db"
        self._init_database()
        print(f"✓ OSControls initialized for {self.system}")
    
    def _init_database(self):
        """Initialize SQLite database for notes and tasks"""
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(str(self.db_path))
            self.cursor = self.conn.cursor()
            
            # Create notes table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create todos table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    completed BOOLEAN DEFAULT 0,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.conn.commit()
        except Exception as e:
            print(f"⚠ Database initialization warning: {e}")
            self.conn = None
            self.cursor = None
    
    def close_database(self):
        """Close database connection"""
        if self.conn:
            try:
                self.conn.close()
                print("✓ Database connection closed")
            except:
                pass
    
    # ============================================================
    # APPLICATION MANAGEMENT
    # ============================================================
    
    def open_application(self, app_name):
        """Open an application"""
        try:
            app_name = app_name.lower().strip()
            print(f"[INFO] Opening {app_name}...")
            
            if self.system == "Windows":
                app_map = {
                    "notepad": "notepad.exe",
                    "calculator": "calc.exe",
                    "paint": "mspaint.exe",
                    "chrome": "chrome.exe",
                    "firefox": "firefox.exe",
                    "edge": "msedge.exe",
                    "explorer": "explorer.exe",
                    "cmd": "cmd.exe",
                    "powershell": "powershell.exe",
                    "word": "winword.exe",
                    "excel": "excel.exe",
                    "powerpoint": "powerpnt.exe",
                }
                
                cmd = app_map.get(app_name, app_name)
                os.startfile(cmd) if cmd in app_map.values() else subprocess.Popen(cmd, shell=True)
                
            elif self.system == "Darwin":  # macOS
                app_map = {
                    "safari": "Safari",
                    "chrome": "Google Chrome",
                    "firefox": "Firefox",
                    "notes": "Notes",
                    "calculator": "Calculator",
                    "terminal": "Terminal",
                }
                
                app = app_map.get(app_name, app_name)
                subprocess.Popen(["open", "-a", app])
                
            elif self.system == "Linux":
                app_map = {
                    "chrome": "google-chrome",
                    "firefox": "firefox",
                    "terminal": "gnome-terminal",
                    "calculator": "gnome-calculator",
                    "files": "nautilus",
                }
                
                cmd = app_map.get(app_name, app_name)
                subprocess.Popen([cmd])
            
            print(f"✓ {app_name} opened")
            
        except Exception as e:
            print(f"❌ Failed to open {app_name}: {e}")
    
    def close_application(self, app_name):
        """Close an application"""
        try:
            app_name = app_name.lower().strip()
            print(f"[INFO] Closing {app_name}...")
            
            for proc in psutil.process_iter(['name']):
                if app_name in proc.info['name'].lower():
                    proc.terminate()
                    print(f"✓ {app_name} closed")
                    return
            
            print(f"⚠ {app_name} not found running")
            
        except Exception as e:
            print(f"❌ Failed to close {app_name}: {e}")
    
    # ============================================================
    # VOLUME CONTROL
    # ============================================================
    
    def adjust_volume(self, level):
        """Adjust system volume (0-100)"""
        try:
            level = max(0, min(100, level))
            print(f"[INFO] Setting volume to {level}%...")
            
            if self.system == "Windows":
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(level / 100, None)
                
            elif self.system == "Darwin":  # macOS
                subprocess.run(["osascript", "-e", f"set volume output volume {level}"])
                
            elif self.system == "Linux":
                subprocess.run(["amixer", "set", "Master", f"{level}%"])
            
            print(f"✓ Volume set to {level}%")
            
        except Exception as e:
            print(f"❌ Failed to adjust volume: {e}")
    
    # ============================================================
    # BRIGHTNESS CONTROL
    # ============================================================
    
    def adjust_brightness(self, level):
        """Adjust screen brightness (0-100)"""
        try:
            level = max(0, min(100, level))
            print(f"[INFO] Setting brightness to {level}%...")
            
            if self.system == "Windows":
                import screen_brightness_control as sbc
                sbc.set_brightness(level)
                
            elif self.system == "Darwin":  # macOS
                subprocess.run(["brightness", str(level / 100)])
                
            elif self.system == "Linux":
                # Use xrandr for Linux
                output = subprocess.check_output(["xrandr", "--current"]).decode()
                for line in output.split('\n'):
                    if " connected" in line:
                        display = line.split()[0]
                        brightness_val = level / 100
                        subprocess.run(["xrandr", "--output", display, "--brightness", str(brightness_val)])
                        break
            
            print(f"✓ Brightness set to {level}%")
            
        except Exception as e:
            print(f"❌ Failed to adjust brightness: {e}")
    
    # ============================================================
    # CONNECTIVITY
    # ============================================================
    
    def toggle_wifi(self, state):
        """Toggle WiFi on/off"""
        try:
            print(f"[INFO] Turning WiFi {state}...")
            
            if self.system == "Windows":
                cmd = "enable" if state == "on" else "disable"
                subprocess.run(f"netsh interface set interface Wi-Fi {cmd}", shell=True)
                
            elif self.system == "Darwin":  # macOS
                cmd = "on" if state == "on" else "off"
                subprocess.run(["networksetup", "-setairportpower", "en0", cmd])
                
            elif self.system == "Linux":
                cmd = "up" if state == "on" else "down"
                subprocess.run(["nmcli", "radio", "wifi", cmd])
            
            print(f"✓ WiFi turned {state}")
            
        except Exception as e:
            print(f"❌ Failed to toggle WiFi: {e}")
    
    def toggle_bluetooth(self, state):
        """Toggle Bluetooth on/off"""
        try:
            print(f"[INFO] Turning Bluetooth {state}...")
            
            if self.system == "Windows":
                print("⚠ Bluetooth control not fully supported on Windows via command line")
                
            elif self.system == "Darwin":  # macOS
                cmd = "on" if state == "on" else "off"
                subprocess.run(["blueutil", "--power", cmd])
                
            elif self.system == "Linux":
                if state == "on":
                    subprocess.run(["bluetoothctl", "power", "on"])
                else:
                    subprocess.run(["bluetoothctl", "power", "off"])
            
            print(f"✓ Bluetooth turned {state}")
            
        except Exception as e:
            print(f"❌ Failed to toggle Bluetooth: {e}")
    
    # ============================================================
    # SYSTEM ACTIONS
    # ============================================================
    
    def lock_computer(self):
        """Lock the computer"""
        try:
            print("[INFO] Locking computer...")
            
            if self.system == "Windows":
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
            elif self.system == "Darwin":  # macOS
                subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"])
            elif self.system == "Linux":
                subprocess.run(["gnome-screensaver-command", "-l"])
            
            print("✓ Computer locked")
            
        except Exception as e:
            print(f"❌ Failed to lock computer: {e}")
    
    def shutdown_computer(self):
        """Shutdown the computer"""
        try:
            print("[INFO] Shutting down computer...")
            
            if self.system == "Windows":
                subprocess.run(["shutdown", "/s", "/t", "10"])
            elif self.system == "Darwin":  # macOS
                subprocess.run(["sudo", "shutdown", "-h", "now"])
            elif self.system == "Linux":
                subprocess.run(["shutdown", "-h", "now"])
            
            print("✓ Shutdown initiated")
            
        except Exception as e:
            print(f"❌ Failed to shutdown: {e}")
    
    def restart_computer(self):
        """Restart the computer"""
        try:
            print("[INFO] Restarting computer...")
            
            if self.system == "Windows":
                subprocess.run(["shutdown", "/r", "/t", "10"])
            elif self.system == "Darwin":  # macOS
                subprocess.run(["sudo", "shutdown", "-r", "now"])
            elif self.system == "Linux":
                subprocess.run(["shutdown", "-r", "now"])
            
            print("✓ Restart initiated")
            
        except Exception as e:
            print(f"❌ Failed to restart: {e}")
    
    # ============================================================
    # FILE OPERATIONS
    # ============================================================
    
    def search_files(self, filename):
        """Search for files"""
        try:
            print(f"[INFO] Searching for {filename}...")
            
            search_paths = [Path.home(), Path.home() / "Documents", Path.home() / "Downloads"]
            found = []
            
            for base_path in search_paths:
                if base_path.exists():
                    for file in base_path.rglob(f"*{filename}*"):
                        found.append(str(file))
                        if len(found) >= 10:  # Limit results
                            break
            
            if found:
                print(f"✓ Found {len(found)} file(s):")
                for f in found[:5]:
                    print(f"  - {f}")
            else:
                print(f"⚠ No files found matching '{filename}'")
            
        except Exception as e:
            print(f"❌ File search failed: {e}")
    
    # ============================================================
    # WEB OPERATIONS
    # ============================================================
    
    def open_website(self, site):
        """Open a website"""
        try:
            sites = {
                "youtube": "https://www.youtube.com",
                "google": "https://www.google.com",
                "gmail": "https://mail.google.com",
                "facebook": "https://www.facebook.com",
                "twitter": "https://www.twitter.com",
                "reddit": "https://www.reddit.com",
                "github": "https://www.github.com",
            }
            
            url = sites.get(site.lower(), f"https://www.{site}.com")
            webbrowser.open(url)
            print(f"✓ Opened {site}")
            
        except Exception as e:
            print(f"❌ Failed to open website: {e}")
    
    def google_search(self, query):
        """Perform a Google search"""
        try:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            print(f"✓ Searching for: {query}")
            
        except Exception as e:
            print(f"❌ Search failed: {e}")
    
    def play_youtube(self, query):
        """Play a YouTube video"""
        try:
            url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(url)
            print(f"✓ Searching YouTube for: {query}")
            
        except Exception as e:
            print(f"❌ YouTube search failed: {e}")
    
    # ============================================================
    # INFORMATION RETRIEVAL
    # ============================================================
    
    def get_time(self):
        """Get current time"""
        try:
            current_time = datetime.now().strftime("%I:%M %p")
            print(f"⏰ Current time: {current_time}")
            return current_time
        except Exception as e:
            print(f"❌ Failed to get time: {e}")
            return None
    
    def get_date(self):
        """Get current date"""
        try:
            current_date = datetime.now().strftime("%B %d, %Y")
            print(f"📅 Current date: {current_date}")
            return current_date
        except Exception as e:
            print(f"❌ Failed to get date: {e}")
            return None
    
    def get_weather(self):
        """Get weather information (requires API integration)"""
        print("⚠ Weather feature requires API integration")
        # TODO: Implement weather API integration
    
    def get_news(self):
        """Get latest news (requires API integration)"""
        print("⚠ News feature requires API integration")
        # TODO: Implement news API integration
    
    def tell_joke(self):
        """Tell a random joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "What do you call a fake noodle? An impasta!",
        ]
        import random
        joke = random.choice(jokes)
        print(f"😄 {joke}")
        return joke
    
    # ============================================================
    # PRODUCTIVITY
    # ============================================================
    
    def take_note(self, note):
        """Save a note"""
        try:
            if not self.cursor:
                print("❌ Database not available")
                return
            
            self.cursor.execute("INSERT INTO notes (content) VALUES (?)", (note,))
            self.conn.commit()
            print(f"✓ Note saved: {note}")
            
        except Exception as e:
            print(f"❌ Failed to save note: {e}")
    
    def read_notes(self):
        """Read all notes"""
        try:
            if not self.cursor:
                print("❌ Database not available")
                return
            
            self.cursor.execute("SELECT content, timestamp FROM notes ORDER BY timestamp DESC LIMIT 10")
            notes = self.cursor.fetchall()
            
            if notes:
                print(f"\n📝 Your notes ({len(notes)}):")
                for content, timestamp in notes:
                    print(f"  [{timestamp}] {content}")
            else:
                print("⚠ No notes found")
            
        except Exception as e:
            print(f"❌ Failed to read notes: {e}")
    
    def add_todo(self, task):
        """Add a todo task"""
        try:
            if not self.cursor:
                print("❌ Database not available")
                return
            
            self.cursor.execute("INSERT INTO todos (task) VALUES (?)", (task,))
            self.conn.commit()
            print(f"✓ Task added: {task}")
            
        except Exception as e:
            print(f"❌ Failed to add task: {e}")
    
    def show_todos(self):
        """Show all todo tasks"""
        try:
            if not self.cursor:
                print("❌ Database not available")
                return
            
            self.cursor.execute("SELECT id, task, completed FROM todos ORDER BY timestamp DESC")
            todos = self.cursor.fetchall()
            
            if todos:
                print(f"\n✅ Your tasks ({len(todos)}):")
                for id, task, completed in todos:
                    status = "✓" if completed else "○"
                    print(f"  {status} [{id}] {task}")
            else:
                print("⚠ No tasks found")
            
        except Exception as e:
            print(f"❌ Failed to show tasks: {e}")
    
    # ============================================================
    # SYSTEM STATUS
    # ============================================================
    
    def get_battery_status(self):
        """Get battery status"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                plugged = "Charging" if battery.power_plugged else "On Battery"
                print(f"🔋 Battery: {percent}% ({plugged})")
                return percent, plugged
            else:
                print("⚠ No battery detected")
                return None
        except Exception as e:
            print(f"❌ Failed to get battery status: {e}")
            return None
    
    def get_system_status(self):
        """Get system status"""
        try:
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            print(f"\n💻 System Status:")
            print(f"  CPU: {cpu}%")
            print(f"  Memory: {memory.percent}% ({memory.used // (1024**3)}GB / {memory.total // (1024**3)}GB)")
            print(f"  Disk: {disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)")
            
            return {
                'cpu': cpu,
                'memory': memory.percent,
                'disk': disk.percent
            }
        except Exception as e:
            print(f"❌ Failed to get system status: {e}")
            return None
    
    # ============================================================
    # WINDOW MANAGEMENT
    # ============================================================
    
    def minimize_window(self):
        """Minimize active window"""
        try:
            if self.system == "Windows":
                import pyautogui
                pyautogui.hotkey('win', 'down')
            print("✓ Window minimized")
        except Exception as e:
            print(f"❌ Failed to minimize window: {e}")
    
    def maximize_window(self):
        """Maximize active window"""
        try:
            if self.system == "Windows":
                import pyautogui
                pyautogui.hotkey('win', 'up')
            print("✓ Window maximized")
        except Exception as e:
            print(f"❌ Failed to maximize window: {e}")
    
    def restore_window(self):
        """Restore active window"""
        try:
            if self.system == "Windows":
                import pyautogui
                pyautogui.hotkey('win', 'down')
            print("✓ Window restored")
        except Exception as e:
            print(f"❌ Failed to restore window: {e}")
    
    # ============================================================
    # GREETING
    # ============================================================
    
    def greet_user(self):
        """Greet the user"""
        try:
            hour = datetime.now().hour
            if hour < 12:
                greeting = "Good morning"
            elif hour < 18:
                greeting = "Good afternoon"
            else:
                greeting = "Good evening"
            
            print(f"\n{greeting}! Welcome to Smart AI Assistant.")
            print("I'm ready to help you with various tasks!")
            
            # Show quick system status
            self.get_battery_status()
            
        except Exception as e:
            print(f"⚠ Greeting failed: {e}")


# Make it available as 'Controls' as well (for compatibility)
Controls = OSControls


if __name__ == "__main__":
    print("Testing OS Controls...")
    controls = OSControls()
    
    print("\nTesting time/date:")
    controls.get_time()
    controls.get_date()
    
    print("\nTesting system status:")
    controls.get_system_status()
    controls.get_battery_status()
    
    print("\nTesting joke:")
    controls.tell_joke()
    
    print("\n✓ OS Controls test complete")