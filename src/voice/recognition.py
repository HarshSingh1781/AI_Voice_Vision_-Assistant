from speech_recognition import Recognizer, Microphone, UnknownValueError, RequestError, WaitTimeoutError
import threading
import time
import queue

class VoiceRecognition:
    def __init__(self, callback=None, energy_threshold=300, dynamic_energy=True):
        """
        Initialize Voice Recognition with optimized settings
        :param callback: Function to call with status updates (text, status_type)
        :param energy_threshold: LOWERED to 300 for better sensitivity (was 4000)
        :param dynamic_energy: Automatically adjust energy threshold
        """
        self.recognizer = Recognizer()
        self.callback = callback
        self.is_listening = False
        self.wake_word = "assistant"
        self.command_queue = queue.Queue()
        self.background_thread = None
        
        # OPTIMIZED recognizer settings for BETTER voice detection
        self.recognizer.energy_threshold = energy_threshold  # LOWERED from 4000 to 300
        self.recognizer.dynamic_energy_threshold = dynamic_energy
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        
        # CRITICAL: Reduced pause threshold for FASTER response
        self.recognizer.pause_threshold = 0.5  # REDUCED from 0.8 to 0.5 seconds
        self.recognizer.phrase_threshold = 0.2  # REDUCED from 0.3 for quicker detection
        self.recognizer.non_speaking_duration = 0.3  # REDUCED from 0.5
        
        # Performance tracking
        self.stats = {
            'total_requests': 0,
            'successful': 0,
            'failed': 0,
            'unknown': 0
        }
        
        # Calibrate on initialization
        self._calibrate_microphone()

    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise - IMPROVED"""
        try:
            with Microphone() as source:
                self._update_status("🎤 Calibrating microphone...", "info")
                # REDUCED calibration time from 1 to 0.5 seconds for faster startup
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                energy = self.recognizer.energy_threshold
                self._update_status(f"✓ Calibrated! Energy: {int(energy)} (Lower = more sensitive)", "success")
        except OSError as e:
            self._update_status(f"❌ Microphone not found: {e}", "error")
        except Exception as e:
            self._update_status(f"⚠ Calibration failed: {e}", "warning")

    def _update_status(self, message, status_type="info"):
        """Send status updates to callback or print to console"""
        print(message)
        if self.callback:
            try:
                self.callback(message, status_type)
            except Exception as e:
                print(f"⚠ Callback error: {e}")

    def get_microphone_list(self):
        """Get list of available microphones"""
        try:
            mic_list = Microphone.list_microphone_names()
            self._update_status(f"📋 Found {len(mic_list)} microphones", "info")
            for i, name in enumerate(mic_list):
                print(f"  [{i}] {name}")
            return mic_list
        except Exception as e:
            self._update_status(f"❌ Could not list microphones: {e}", "error")
            return []

    def listen(self, timeout=10, phrase_time_limit=None, microphone_index=None):
        """
        Listen for audio input - OPTIMIZED for better detection
        :param timeout: INCREASED to 10 seconds (was 5)
        :param phrase_time_limit: No limit by default (was 10)
        :param microphone_index: Specific microphone to use
        :return: Audio data or None
        """
        try:
            with Microphone(device_index=microphone_index) as source:
                self._update_status("🎧 Listening... (Speak clearly)", "listening")
                
                # QUICK ambient adjustment - don't over-adjust
                self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                
                # Listen with LONGER timeout for better capture
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                self._update_status("⏳ Processing audio...", "processing")
                return audio
                
        except WaitTimeoutError:
            self._update_status("⏱ No speech detected in time", "warning")
            return None
        except OSError as e:
            self._update_status(f"❌ Microphone error: {e}", "error")
            return None
        except Exception as e:
            self._update_status(f"❌ Listen error: {e}", "error")
            return None

    def recognize_speech(self, audio, language="en-US", show_all=False):
        """
        Convert audio to text - IMPROVED with better error handling
        :param audio: Audio data from microphone
        :param language: Language code (default: en-US)
        :param show_all: Show all alternatives
        :return: Recognized text or None
        """
        if audio is None:
            return None
        
        self.stats['total_requests'] += 1
        
        try:
            self._update_status("🔄 Recognizing...", "processing")
            
            # Use show_all for better results
            if show_all:
                result = self.recognizer.recognize_google(audio, language=language, show_all=True)
                if result and 'alternative' in result:
                    text = result['alternative'][0]['transcript']
                else:
                    text = self.recognizer.recognize_google(audio, language=language)
            else:
                text = self.recognizer.recognize_google(audio, language=language)
            
            self._update_status(f"✓ Recognized: '{text}'", "success")
            self.stats['successful'] += 1
            return text
            
        except UnknownValueError:
            self.stats['unknown'] += 1
            self._update_status("❌ Could not understand. Speak clearly and louder.", "error")
            return None
            
        except RequestError as e:
            self.stats['failed'] += 1
            self._update_status(f"❌ API Error: {e}", "error")
            return None
            
        except Exception as e:
            self.stats['failed'] += 1
            self._update_status(f"❌ Recognition error: {e}", "error")
            return None

    def listen_and_recognize(self, timeout=10, phrase_time_limit=None, language="en-US", microphone_index=None):
        """
        OPTIMIZED: Combined listen and recognize in one call
        :return: Recognized text or None
        """
        audio = self.listen(
            timeout=timeout, 
            phrase_time_limit=phrase_time_limit, 
            microphone_index=microphone_index
        )
        if audio:
            return self.recognize_speech(audio, language=language)
        return None

    def continuous_listen(self, command_handler=None, stop_phrase="stop listening", use_wake_word=False):
        """
        IMPROVED: Continuously listen with better error recovery
        """
        self.is_listening = True
        
        self._update_status(f"🔊 Listening continuously. Say '{stop_phrase}' to stop.", "info")
        
        consecutive_failures = 0
        max_consecutive_failures = 3  # REDUCED from 5 for quicker recovery
        
        while self.is_listening:
            try:
                # OPTIMIZED: Longer timeout, no phrase limit for natural speech
                command = self.listen_and_recognize(
                    timeout=15,  # INCREASED for better detection
                    phrase_time_limit=None  # No limit for natural speech
                )
                
                if command:
                    consecutive_failures = 0  # Reset on success
                    
                    # Check for stop phrase
                    if stop_phrase.lower() in command.lower():
                        self._update_status("🛑 Stop command received", "info")
                        self.is_listening = False
                        break
                    
                    # Handle command
                    if command_handler:
                        try:
                            command_handler(command)
                        except Exception as e:
                            self._update_status(f"❌ Handler error: {e}", "error")
                    else:
                        self.command_queue.put(command)
                else:
                    consecutive_failures += 1
                    
                    if consecutive_failures >= max_consecutive_failures:
                        self._update_status(f"⚠ {consecutive_failures} failures. Recalibrating...", "warning")
                        self._calibrate_microphone()
                        consecutive_failures = 0  # Reset after recalibration
                        
            except KeyboardInterrupt:
                self._update_status("⚠ Interrupted", "warning")
                self.is_listening = False
                break
            except Exception as e:
                self._update_status(f"❌ Error: {e}", "error")
                consecutive_failures += 1
                time.sleep(0.5)  # Brief pause
                
        self._update_status("✓ Stopped listening", "success")

    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        self._update_status("🛑 Stop requested", "info")

    def start_background_listening(self, command_handler=None, use_wake_word=False):
        """
        Start listening in background thread
        """
        if self.background_thread and self.background_thread.is_alive():
            self._update_status("⚠ Already running", "warning")
            return self.background_thread
        
        self.background_thread = threading.Thread(
            target=self.continuous_listen, 
            args=(command_handler,),
            kwargs={'use_wake_word': use_wake_word},
            daemon=True
        )
        self.background_thread.start()
        self._update_status("✓ Background listening started", "success")
        return self.background_thread

    def get_next_command(self, timeout=None):
        """Get next command from queue"""
        try:
            return self.command_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_statistics(self):
        """Get recognition statistics"""
        total = self.stats['total_requests']
        if total == 0:
            return "📊 No attempts yet"
        
        success_rate = (self.stats['successful'] / total) * 100
        return (f"📊 Statistics:\n"
                f"  Total: {total}\n"
                f"  Successful: {self.stats['successful']} ({success_rate:.1f}%)\n"
                f"  Failed: {self.stats['failed']}\n"
                f"  Unknown: {self.stats['unknown']}")

    def reset_statistics(self):
        """Reset all statistics"""
        self.stats = {'total_requests': 0, 'successful': 0, 'failed': 0, 'unknown': 0}

    def test_microphone(self, duration=5):
        """
        Test microphone by listening for a duration and showing energy levels
        """
        try:
            with Microphone() as source:
                self._update_status(f"🎤 Testing mic for {duration}s. Speak now!", "info")
                
                for i in range(duration):
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    energy = self.recognizer.energy_threshold
                    self._update_status(f"  Energy level: {int(energy)}", "info")
                    time.sleep(0.5)
                
                self._update_status("✓ Mic test complete", "success")
                
        except Exception as e:
            self._update_status(f"❌ Test failed: {e}", "error")


# Example usage
if __name__ == "__main__":
    def status_callback(message, status_type):
        """Handle status updates"""
        print(f"[{status_type.upper()}] {message}")
    
    def command_handler(command):
        """Handle recognized commands"""
        print(f"\n🎯 COMMAND: {command}\n")
    
    # Initialize with OPTIMIZED settings
    voice = VoiceRecognition(
        callback=status_callback,
        energy_threshold=300,  # LOWER threshold for better sensitivity
        dynamic_energy=True
    )
    
    # List microphones
    print("\n=== Available Microphones ===")
    voice.get_microphone_list()
    
    # Test microphone
    print("\n=== Testing Microphone ===")
    voice.test_microphone(duration=3)
    
    # Test single recognition
    print("\n=== Single Recognition Test ===")
    print("Speak now...")
    result = voice.listen_and_recognize(timeout=10)
    print(f"Result: {result}")
    
    # Show stats
    print("\n" + voice.get_statistics())
    
    # Test continuous listening
    print("\n=== Continuous Listening ===")
    print("Say commands. Say 'stop listening' to quit.")
    voice.continuous_listen(command_handler=command_handler)