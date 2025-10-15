from cryptography.fernet import Fernet
import speech_recognition as sr

class Personalization:
    def __init__(self):
        self.voice_auth_key = None
        self.recognizer = sr.Recognizer()

    def generate_voice_auth_key(self):
        self.voice_auth_key = Fernet.generate_key()
        return self.voice_auth_key

    def authenticate_voice(self, audio_data):
        if self.voice_auth_key is None:
            raise ValueError("Voice authentication key not set.")
        
        # Simulate voice authentication process
        try:
            command = self.recognizer.recognize_google(audio_data)
            # Here you would implement the logic to verify the command against stored voice data
            return command
        except sr.UnknownValueError:
            return "Could not understand audio"
        except sr.RequestError as e:
            return f"Could not request results from Google Speech Recognition service; {e}"

    def encrypt_command(self, command):
        if self.voice_auth_key is None:
            raise ValueError("Voice authentication key not set.")
        
        fernet = Fernet(self.voice_auth_key)
        encrypted_command = fernet.encrypt(command.encode())
        return encrypted_command

    def decrypt_command(self, encrypted_command):
        if self.voice_auth_key is None:
            raise ValueError("Voice authentication key not set.")
        
        fernet = Fernet(self.voice_auth_key)
        decrypted_command = fernet.decrypt(encrypted_command).decode()
        return decrypted_command