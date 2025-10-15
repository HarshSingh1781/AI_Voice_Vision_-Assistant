"""
Optimized Text-to-Speech with better performance and reliability
"""
import threading
import queue
import time

# Try to import pyttsx3 (offline TTS - PREFERRED)
try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False
    print("⚠ pyttsx3 not installed. Install with: pip install pyttsx3")

# Try to import gTTS (online TTS - FALLBACK)
try:
    from gtts import gTTS
    import os
    import platform
    import tempfile
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False
    print("⚠ gTTS not installed. Install with: pip install gtts")


class OfflineTextToSpeech:
    """
    OPTIMIZED Offline TTS using pyttsx3 - MUCH FASTER, no internet needed
    This should be your PRIMARY choice for the assistant
    """
    def __init__(self, rate=175, volume=0.9):
        """
        Initialize offline TTS with optimized settings
        :param rate: Speech rate (words per minute) - 175 is natural
        :param volume: Volume level 0.0 to 1.0
        """
        self.available = False
        self.engine = None
        self.speech_queue = queue.Queue()
        self.worker_thread = None
        self.is_speaking = False
        self.stop_requested = False
        
        if not HAS_PYTTSX3:
            print("❌ pyttsx3 not available. Install: pip install pyttsx3")
            return
        
        try:
            # Initialize engine
            self.engine = pyttsx3.init()
            
            # OPTIMIZED settings for natural speech
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            
            # Try to set a better voice (female voices often sound clearer)
            self._set_best_voice()
            
            self.available = True
            print("✓ Offline TTS (pyttsx3) initialized")
            
            # Start worker thread for non-blocking speech
            self._start_worker()
            
        except Exception as e:
            print(f"❌ pyttsx3 init failed: {e}")
            self.available = False

    def _set_best_voice(self):
        """Try to select the best available voice"""
        try:
            voices = self.engine.getProperty('voices')
            
            # Prefer female voices (often clearer)
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    print(f"  → Using voice: {voice.name}")
                    return
            
            # Fallback to first available voice
            if voices:
                self.engine.setProperty('voice', voices[0].id)
                print(f"  → Using voice: {voices[0].name}")
                
        except Exception as e:
            print(f"⚠ Could not set voice: {e}")

    def _start_worker(self):
        """Start background worker thread for non-blocking speech"""
        def worker():
            while not self.stop_requested:
                try:
                    # Get text from queue with timeout
                    text = self.speech_queue.get(timeout=0.5)
                    
                    if text:
                        self.is_speaking = True
                        try:
                            self.engine.say(text)
                            self.engine.runAndWait()
                        except Exception as e:
                            print(f"⚠ Speech error: {e}")
                        finally:
                            self.is_speaking = False
                            
                    self.speech_queue.task_done()
                    
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"⚠ Worker error: {e}")
        
        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()

    def speak(self, text, blocking=False):
        """
        Speak text - OPTIMIZED for immediate response
        :param text: Text to speak
        :param blocking: If True, wait for speech to complete (NOT RECOMMENDED)
        """
        if not self.available or not text or text.strip() == "":
            return
        
        try:
            if blocking:
                # BLOCKING mode - wait for completion (slower)
                self.engine.say(text)
                self.engine.runAndWait()
            else:
                # NON-BLOCKING mode - queue for background speech (RECOMMENDED)
                self.speech_queue.put(text)
                
        except Exception as e:
            print(f"⚠ Speak error: {e}")

    def is_busy(self):
        """Check if currently speaking"""
        return self.is_speaking or not self.speech_queue.empty()

    def stop(self):
        """Stop current speech"""
        if self.available:
            try:
                self.engine.stop()
                # Clear queue
                while not self.speech_queue.empty():
                    try:
                        self.speech_queue.get_nowait()
                    except queue.Empty:
                        break
            except Exception as e:
                print(f"⚠ Stop error: {e}")

    def set_rate(self, rate):
        """Change speech rate (words per minute)"""
        if self.available:
            try:
                self.engine.setProperty('rate', rate)
                print(f"✓ Rate set to {rate} wpm")
            except Exception as e:
                print(f"⚠ Could not set rate: {e}")

    def set_volume(self, volume):
        """Change volume (0.0 to 1.0)"""
        if self.available:
            try:
                self.engine.setProperty('volume', volume)
                print(f"✓ Volume set to {volume}")
            except Exception as e:
                print(f"⚠ Could not set volume: {e}")

    def list_voices(self):
        """List all available voices"""
        if self.available:
            try:
                voices = self.engine.getProperty('voices')
                print(f"\n📢 Available voices ({len(voices)}):")
                for i, voice in enumerate(voices):
                    print(f"  [{i}] {voice.name} ({voice.id})")
                return voices
            except Exception as e:
                print(f"⚠ Could not list voices: {e}")
        return []

    def set_voice(self, voice_index=None, voice_id=None):
        """Change voice by index or ID"""
        if not self.available:
            return
        
        try:
            voices = self.engine.getProperty('voices')
            
            if voice_id:
                self.engine.setProperty('voice', voice_id)
                print(f"✓ Voice set by ID")
            elif voice_index is not None and 0 <= voice_index < len(voices):
                self.engine.setProperty('voice', voices[voice_index].id)
                print(f"✓ Voice set to: {voices[voice_index].name}")
            else:
                print("⚠ Invalid voice selection")
                
        except Exception as e:
            print(f"⚠ Could not set voice: {e}")

    def cleanup(self):
        """Clean up resources"""
        self.stop_requested = True
        if self.worker_thread:
            self.worker_thread.join(timeout=2)

    def __del__(self):
        """Destructor"""
        self.cleanup()


class TextToSpeech:
    """
    FALLBACK: Online TTS using Google Text-to-Speech (gTTS)
    Use this only if pyttsx3 is not available
    Slower and requires internet connection
    """
    def __init__(self, language='en', use_cache=True):
        self.language = language
        self.use_cache = use_cache
        self.available = HAS_GTTS
        
        if not self.available:
            print("❌ gTTS not available. Install: pip install gtts")
            return
        
        import tempfile
        from pathlib import Path
        
        self.cache_dir = Path(tempfile.gettempdir()) / "tts_cache"
        self.temp_files = []
        self.system = platform.system()
        
        if self.use_cache:
            self.cache_dir.mkdir(exist_ok=True)
        
        print("✓ Online TTS (gTTS) initialized")

    def speak(self, text, blocking=False):
        """
        Speak using online TTS - SLOWER than offline
        :param text: Text to speak
        :param blocking: Wait for completion
        """
        if not self.available or not text or text.strip() == "":
            return
        
        if blocking:
            self._speak_internal(text)
        else:
            threading.Thread(target=self._speak_internal, args=(text,), daemon=True).start()

    def _speak_internal(self, text):
        """Internal TTS generation and playback"""
        try:
            # Generate cache filename
            cache_file = None
            if self.use_cache:
                import hashlib
                text_hash = hashlib.md5(text.encode()).hexdigest()
                cache_file = self.cache_dir / f"{text_hash}_{self.language}.mp3"
            
            # Check cache
            if cache_file and cache_file.exists():
                audio_file = str(cache_file)
            else:
                # Generate TTS
                tts = gTTS(text=text, lang=self.language, slow=False)
                
                if cache_file:
                    audio_file = str(cache_file)
                else:
                    audio_file = tempfile.mktemp(suffix=".mp3", prefix="tts_")
                    self.temp_files.append(audio_file)
                
                tts.save(audio_file)
            
            # Play audio
            self._play_audio(audio_file)
            
            # Cleanup temp file
            if not self.use_cache:
                time.sleep(1)
                self._cleanup_file(audio_file)
                
        except Exception as e:
            print(f"❌ TTS error: {e}")

    def _play_audio(self, audio_file):
        """Play audio based on OS"""
        try:
            if self.system == "Windows":
                os.system(f'start /min "" "{audio_file}"')
            elif self.system == "Darwin":
                os.system(f'afplay "{audio_file}"')
            else:  # Linux
                for player in ['mpg123', 'ffplay -nodisp -autoexit', 'cvlc --play-and-exit', 'mplayer']:
                    if os.system(f'which {player.split()[0]} > /dev/null 2>&1') == 0:
                        os.system(f'{player} "{audio_file}" > /dev/null 2>&1 &')
                        break
        except Exception as e:
            print(f"❌ Playback error: {e}")

    def _cleanup_file(self, filepath):
        """Remove temporary file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            print(f"⚠ Cleanup: {e}")

    def clear_cache(self):
        """Clear TTS cache"""
        if self.cache_dir.exists():
            for file in self.cache_dir.glob("*.mp3"):
                try:
                    file.unlink()
                except:
                    pass
            print("✓ Cache cleared")

    def cleanup(self):
        """Clean up temp files"""
        for file in self.temp_files:
            self._cleanup_file(file)
        self.temp_files.clear()

    def __del__(self):
        self.cleanup()


# Test function
if __name__ == "__main__":
    print("="*60)
    print("Testing Optimized Text-to-Speech")
    print("="*60 + "\n")
    
    # Test 1: Offline TTS (RECOMMENDED - FAST)
    print("1. Testing OFFLINE TTS (pyttsx3) - RECOMMENDED:")
    offline = OfflineTextToSpeech(rate=175, volume=0.9)
    
    if offline.available:
        print("   Available voices:")
        offline.list_voices()
        
        print("\n   Testing speech (non-blocking):")
        offline.speak("Hello! This is offline text to speech. It's much faster.")
        
        # Wait for speech to complete
        time.sleep(3)
        
        print("\n   Testing faster rate:")
        offline.set_rate(200)
        offline.speak("This is faster speech.")
        time.sleep(2)
        
        print("\n   Testing slower rate:")
        offline.set_rate(150)
        offline.speak("This is slower speech.")
        time.sleep(3)
        
    else:
        print("   ❌ Offline TTS not available\n")
    
    # Test 2: Online TTS (FALLBACK - SLOW)
    print("\n2. Testing ONLINE TTS (gTTS) - FALLBACK:")
    online = TextToSpeech(use_cache=True)
    
    if online.available:
        print("   Generating speech (may take a moment)...")
        online.speak("Hello! This is online Google text to speech. It's slower but works without pyttsx3.", blocking=True)
    else:
        print("   ❌ Online TTS not available\n")
    
    print("\n" + "="*60)
    print("Testing complete!")
    print("\nRECOMMENDATION: Use OfflineTextToSpeech for best performance")
    print("="*60)