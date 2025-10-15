"""
Startup Configuration for Smart AI Assistant
Suppress warnings and configure environment variables
"""

import os
import sys
import warnings
import logging

def configure_environment():
    """Configure environment to suppress warnings and optimize performance"""
    
    # ============================================================
    # SUPPRESS TENSORFLOW WARNINGS
    # ============================================================
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # 0=all, 1=info, 2=warning, 3=error
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN optimizations
    os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Disable GPU (if you want CPU only)
    
    # ============================================================
    # SUPPRESS TRANSFORMERS/HUGGINGFACE WARNINGS
    # ============================================================
    os.environ['TRANSFORMERS_VERBOSITY'] = 'error'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # ============================================================
    # SUPPRESS PYTHON WARNINGS
    # ============================================================
    warnings.filterwarnings('ignore')
    warnings.filterwarnings('ignore', category=DeprecationWarning)
    warnings.filterwarnings('ignore', category=FutureWarning)
    warnings.filterwarnings('ignore', category=UserWarning)
    
    # ============================================================
    # CONFIGURE LOGGING
    # ============================================================
    # Suppress TensorFlow logging
    logging.getLogger('tensorflow').setLevel(logging.ERROR)
    logging.getLogger('transformers').setLevel(logging.ERROR)
    logging.getLogger('absl').setLevel(logging.ERROR)
    
    # Set general logging level
    logging.basicConfig(
        level=logging.WARNING,
        format='%(levelname)s: %(message)s'
    )
    
    # ============================================================
    # SUPPRESS SPECIFIC LIBRARY WARNINGS
    # ============================================================
    try:
        import transformers
        transformers.logging.set_verbosity_error()
    except ImportError:
        pass
    
    try:
        import tensorflow as tf
        tf.get_logger().setLevel('ERROR')
        tf.autograph.set_verbosity(0)
    except ImportError:
        pass
    
    # ============================================================
    # OPTIMIZE PERFORMANCE
    # ============================================================
    # Limit TensorFlow memory growth (prevents GPU memory issues)
    try:
        import tensorflow as tf
        gpus = tf.config.list_physical_devices('GPU')
        if gpus:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
    except:
        pass


def print_startup_banner():
    """Print a clean startup banner"""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║          🤖 SMART AI ASSISTANT v1.0                       ║
║                                                           ║
║          Intelligent Voice & Vision Assistant            ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    print(banner)


def check_dependencies():
    """Check if all required dependencies are installed"""
    required_modules = {
        'tkinter': 'GUI Framework',
        'speech_recognition': 'Voice Recognition',
        'gtts': 'Text-to-Speech',
        'cv2': 'Computer Vision (OpenCV)',
        'psutil': 'System Utilities',
        'pyautogui': 'GUI Automation',
    }
    
    optional_modules = {
        'pyttsx3': 'Offline TTS',
        'tensorflow': 'Machine Learning',
        'transformers': 'NLP Models',
        'pycaw': 'Windows Audio Control',
        'screen_brightness_control': 'Brightness Control',
    }
    
    missing_required = []
    missing_optional = []
    
    # Check required modules
    for module, description in required_modules.items():
        try:
            __import__(module)
        except ImportError:
            missing_required.append(f"{module} ({description})")
    
    # Check optional modules
    for module, description in optional_modules.items():
        try:
            __import__(module)
        except ImportError:
            missing_optional.append(f"{module} ({description})")
    
    # Print results
    if missing_required:
        print("\n❌ Missing Required Dependencies:")
        for module in missing_required:
            print(f"   • {module}")
        print("\nInstall with: pip install <package_name>")
        return False
    
    if missing_optional:
        print("\n⚠️  Missing Optional Dependencies (some features may be limited):")
        for module in missing_optional:
            print(f"   • {module}")
    
    return True


def get_system_info():
    """Get and display system information"""
    import platform
    
    info = {
        'OS': platform.system(),
        'OS Version': platform.version(),
        'Python Version': platform.python_version(),
        'Machine': platform.machine(),
        'Processor': platform.processor(),
    }
    
    print("\n📊 System Information:")
    for key, value in info.items():
        # Truncate long values
        if len(str(value)) > 60:
            value = str(value)[:57] + "..."
        print(f"   {key}: {value}")
    
    return info


# ============================================================
# AUTO-CONFIGURE ON IMPORT
# ============================================================
configure_environment()


if __name__ == "__main__":
    print_startup_banner()
    print("\n🔧 Configuring environment...")
    configure_environment()
    
    print("\n✓ Environment configured")
    print("\n🔍 Checking dependencies...")
    
    if check_dependencies():
        print("\n✓ All required dependencies installed")
    else:
        print("\n❌ Please install missing dependencies")
        sys.exit(1)
    
    get_system_info()
    
    print("\n✓ Ready to start Smart AI Assistant!")
    print("="*60)
