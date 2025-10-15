import tkinter as tk
from gui.gui import SmartAssistantGUI as GUI
from voice.recognition import VoiceRecognition
from voice.synthesis import TextToSpeech  # ✅ No alias to avoid conflict
from vision.computer_vision import ComputerVisionAssistant as ComputerVision
from os_controls.controls import OSControls
from automation.automation import AutomationAssistant as Automation
from ai.intelligence import Intelligence as AIIntelligence
from security.personalization import Personalization as SecurityPersonalization

def main():
    root = tk.Tk()
    gui = GUI(root)

    voice_recognition = VoiceRecognition()
    voice_synthesis = TextToSpeech()  # ✅ No conflict here
    computer_vision = ComputerVision()
    os_controls = OSControls()
    automation = Automation()
    ai_intelligence = AIIntelligence()
    security_personalization = SecurityPersonalization()

    gui.initialize()
    voice_recognition.initialize()
    voice_synthesis.initialize()
    computer_vision.initialize()
    os_controls.initialize()
    automation.initialize()
    ai_intelligence.initialize()
    security_personalization.initialize()

    root.mainloop()

if __name__ == "__main__":
    main()