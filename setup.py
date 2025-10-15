from setuptools import setup, find_packages

setup(
    name='smart-ai-assistant',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='A Smart AI Voice + Vision Assistant with voice recognition, OS-level controls, automation, AI-powered intelligence, computer vision, and security personalization.',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'speechrecognition',
        'pyttsx3',
        'opencv-python',
        'numpy',
        'pandas',
        'tkinter',
        'vosk',
        'schedule',
        'cryptography'
    ],
    entry_points={
        'console_scripts': [
            'smart-ai-assistant=main:main',  # Adjust this based on your main function location
        ],
    },
)