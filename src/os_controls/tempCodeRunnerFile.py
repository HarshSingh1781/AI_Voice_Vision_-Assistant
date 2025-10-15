from gtts import gTTS
import os
import platform
import tempfile
import threading
from pathlib import Path
import time

class TextToSpeech:
    def __init__(self, language='en', use_cache=True):
        self.language = language
        self.use_cache = use_cache
        self.cache_dir = Path(tempfile.gettempdir()) / "tts_cache"
        self.temp_files = []
        
        # Create cache directory
        if self.use_cache:
            self.cache_dir.mkdir(exist_ok=True)
        
        # Detect OS for proper audio playback
        self.system = platform.system()
        
    def speak(self, text, blocking=False):
        """
        Convert text to speech and play it
        
        Args:
            text (str): Text to speak
            blocking (bool): If True, wait for speech to complete
        """
        if blocking:
            self._speak_internal(text)
        else:
            # Non-blocking: run in separate thread
            thread = threading.Thread(target=self._speak_internal, args=(text,), daemon=True)
            thread.start()
    
    def _speak_internal(self, text):
        """Internal method to handle TTS generation and playback"""
        if not text or text.strip() == "":
            print("⚠ Empty text provided to TTS")
            return
            
        try:
            # Generate cache filename
            cache_file = None
            if self.use_cache:
                import hashlib
                text_hash = hashlib.md5(text.encode()).hexdigest()
                cache_file = self.cache_dir / f"{text_hash}_{self.language}.mp3"
            
            # Check cache first
            if cache_file and cache_file.exists():
                audio_file = str(cache_file)
            else:
                # Generate new TTS
                tts = gTTS(text=text, lang=self.language, slow=False)
                
                # Save to cache or temp file
                if cache_file:
                    audio_file = str(cache_file)
                else:
                    audio_file = tempfile.mktemp(suffix=".mp3", prefix="tts_")
                    self.temp_files.append(audio_file)
                
                tts.save(audio_file)
            
            # Play audio based on OS
            self._play_audio(audio_file)
            
            # Clean up temp file after playback (if not cached)
            if not self.use_cache:
                time.sleep(1)  # Wait for playback to start
                self._cleanup_file(audio_file)
                
        except Exception as e:
            print(f"❌ TTS Error: {e}")
    
    def _play_audio(self, audio_file):
        """Play audio file based on operating system"""
        try:
            if self.system == "Windows":
                os.system(f'start "" "{audio_file}"')
            elif self.system == "Darwin":  # macOS
                os.system(f'afplay "{audio_file}"')
            elif self.system == "Linux":
                # Try multiple players
                for player in ['mpg123', 'ffplay', 'cvlc', 'mplayer']:
                    if os.system(f'which {player} > /dev/null 2>&1') == 0:
                        os.system(f'{player} "{audio_file}" > /dev/null 2>&1 &')
                        break
            else:
                print(f"⚠ Unsupported OS: {self.system}")
        except Exception as e:
            print(f"❌ Audio playback error: {e}")
    
    def _cleanup_file(self, filepath):
        """Safely remove a file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            print(f"⚠ Cleanup warning: {e}")
    
    def clear_cache(self):
        """Clear all cached TTS files"""
        if self.cache_dir.exists():
            for file in self.cache_dir.glob("*.mp3"):
                try:
                    file.unlink()
                except Exception as e:
                    print(f"⚠ Could not delete {file}: {e}")
            print("✓ TTS cache cleared")
    
    def cleanup(self):
        """Clean up all temporary files"""
        for file in self.temp_files:
            self._cleanup_file(file)
        self.temp_files.clear()
    
    def set_language(self, language):
        """Change the TTS language"""
        self.language = language
        print(f"✓ Language set to: {language}")
    
    def __del__(self):
        """Destructor to clean up resources"""
        self.cleanup()


# Alternative: Use pyttsx3 for offline TTS (faster, no internet needed)
class OfflineTextToSpeech:
    """Offline TTS using pyttsx3 - faster and no internet required"""
    def __init__(self):
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.available = True
            
            # Configure voice properties
            self.engine.setProperty('rate', 175)  # Speed
            self.engine.setProperty('volume', 0.9)  # Volume
        except Exception as e:
            print(f"❌ pyttsx3 not available: {e}")
            self.available = False
    
    def speak(self, text, blocking=False):
        """Speak text using offline TTS"""
        if not self.available:
            print("⚠ Offline TTS not available")
            return
        
        if blocking:
            self.engine.say(text)
            self.engine.runAndWait()
        else:
            def _speak():
                self.engine.say(text)
                self.engine.runAndWait()
            threading.Thread(target=_speak, daemon=True).start()
    
    def set_voice(self, voice_index=0):
        """Change voice (0 for male, 1 for female typically)"""
        if self.available:
            voices = self.engine.getProperty('voices')
            if 0 <= voice_index < len(voices):
                self.engine.setProperty('voice', voices[voice_index].id)
    
    def set_rate(self, rate):
        """Set speaking rate (words per minute)"""
        if self.available:
            self.engine.setProperty('rate', rate)


if __name__ == "__main__":
    print("Testing gTTS (Online):")
    tts = TextToSpeech(use_cache=True)
    tts.speak("Hello, I am your smart AI assistant using Google Text to Speech.", blocking=True)
    
    print("\nTesting pyttsx3 (Offline) - install with: pip install pyttsx3")
    offline_tts = OfflineTextToSpeech()
    if offline_tts.available:
        offline_tts.speak("This is offline text to speech, much faster!", blocking=True)