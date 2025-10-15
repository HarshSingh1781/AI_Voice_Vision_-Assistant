import cv2
import numpy as np
import os
import pyttsx3
import threading
import time
from collections import deque
from pathlib import Path

class ComputerVisionAssistant:
    def __init__(self, callback=None, use_threading=True):
        """
        Initialize Computer Vision Assistant
        :param callback: Function to call with status updates (text, status_type)
        :param use_threading: Use separate thread for TTS to avoid blocking
        """
        self.callback = callback
        self.use_threading = use_threading
        
        # Initialize text-to-speech
        self.tts_available = False
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 175)
            self.engine.setProperty('volume', 0.9)
            self.tts_available = True
        except Exception as e:
            self._update_status(f"⚠ TTS initialization failed: {e}", "warning")
        
        # Load face detection model
        try:
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            self.body_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_upperbody.xml'
            )
            self.eye_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_eye.xml'
            )
            self._update_status("✓ Cascade classifiers loaded", "success")
        except Exception as e:
            self._update_status(f"❌ Failed to load cascade classifiers: {e}", "error")
        
        # Dynamically resolve model directory
        base_dir = Path(__file__).parent.parent
        self.model_dir = base_dir / "models"
        self.model_dir.mkdir(exist_ok=True)
        
        # Load MobileNet-SSD
        self.object_detector = None
        self._load_mobilenet()
        
        # COCO class labels for MobileNet-SSD
        self.class_labels = {
            0: 'background', 1: 'airplane', 2: 'bicycle', 3: 'bird', 4: 'boat',
            5: 'bottle', 6: 'bus', 7: 'car', 8: 'cat', 9: 'chair',
            10: 'cow', 11: 'dining table', 12: 'dog', 13: 'horse',
            14: 'motorbike', 15: 'person', 16: 'potted plant',
            17: 'sheep', 18: 'sofa', 19: 'train', 20: 'tv monitor'
        }
        
        # Enhanced categorization
        self.vehicles = ['airplane', 'bicycle', 'boat', 'bus', 'car', 'motorbike', 'train']
        self.animals = ['bird', 'cat', 'cow', 'dog', 'horse', 'sheep']
        self.tools = ['bottle', 'chair', 'dining table', 'potted plant', 'sofa', 'tv monitor']
        
        # Detection history for voice announcement
        self.last_announced = {}
        self.announcement_cooldown = 3  # seconds
        self.detection_history = deque(maxlen=30)  # Track last 30 frames
        
        # YOLO setup
        self.use_yolo = False
        self.yolo_net = None
        self._load_yolo()
        
        # Performance tracking
        self.stats = {
            'total_frames': 0,
            'avg_fps': 0.0,
            'total_detections': 0
        }
        self.fps_history = deque(maxlen=30)
        
        # Camera state
        self.camera_active = False
        self.camera_thread = None
        self.stop_camera_flag = False
        
        # OCR engine
        self.ocr_available = False
        try:
            import pytesseract
            self.pytesseract = pytesseract
            self.ocr_available = True
            self._update_status("✓ OCR (Tesseract) available", "success")
        except ImportError:
            self._update_status("⚠ OCR unavailable (install pytesseract)", "warning")

    def _update_status(self, message, status_type="info"):
        """Send status updates to callback or print to console"""
        print(message)
        if self.callback:
            try:
                self.callback(message, status_type)
            except Exception as e:
                print(f"⚠ Callback error: {e}")

    def _load_mobilenet(self):
        """Load MobileNet-SSD model"""
        proto_path = self.model_dir / "deploy.prototxt"
        model_path = self.model_dir / "mobilenet.caffemodel"

        if proto_path.exists() and model_path.exists():
            try:
                self.object_detector = cv2.dnn.readNetFromCaffe(
                    str(proto_path), str(model_path)
                )
                self._update_status("✓ MobileNet-SSD loaded successfully", "success")
            except Exception as e:
                self._update_status(f"❌ Failed to load MobileNet: {e}", "error")
        else:
            self._update_status(
                f"⚠ MobileNet models not found in {self.model_dir}. "
                "Download from: https://github.com/chuanqi305/MobileNet-SSD",
                "warning"
            )

    def _load_yolo(self):
        """Load YOLO model if available"""
        yolo_weights = self.model_dir / "yolov3.weights"
        yolo_cfg = self.model_dir / "yolov3.cfg"
        
        if yolo_weights.exists() and yolo_cfg.exists():
            try:
                self._update_status("📦 Loading YOLO model (this may take a moment)...", "info")
                self.yolo_net = cv2.dnn.readNet(str(yolo_weights), str(yolo_cfg))
                
                # Use GPU if available
                if cv2.cuda.getCudaEnabledDeviceCount() > 0:
                    self.yolo_net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
                    self.yolo_net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
                    self._update_status("✓ YOLO using CUDA GPU acceleration", "success")
                
                self.use_yolo = True
                
                # Load COCO class names
                coco_names = self.model_dir / "coco.names"
                if coco_names.exists():
                    with open(coco_names, 'r') as f:
                        self.yolo_classes = [line.strip() for line in f.readlines()]
                else:
                    self.yolo_classes = self._get_default_coco_classes()
                
                self._categorize_yolo_classes()
                self._update_status("✓ YOLO model loaded successfully", "success")
                
            except Exception as e:
                self._update_status(f"❌ Failed to load YOLO: {e}", "error")
                self.use_yolo = False
        else:
            self._update_status(
                "⚠ YOLO model not found. Using MobileNet-SSD only. "
                "Download YOLOv3 from: https://pjreddie.com/darknet/yolo/",
                "info"
            )

    def _get_default_coco_classes(self):
        """Return default COCO class names"""
        return [
            'person', 'bicycle', 'car', 'motorbike', 'airplane', 'bus', 'train', 'truck', 'boat',
            'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
            'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
            'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
            'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
            'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
            'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake',
            'chair', 'sofa', 'pottedplant', 'bed', 'diningtable', 'toilet', 'tvmonitor', 'laptop',
            'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
        ]

    def _categorize_yolo_classes(self):
        """Categorize YOLO classes"""
        self.yolo_vehicles = ['bicycle', 'car', 'motorbike', 'airplane', 'bus', 'train', 'truck', 'boat']
        self.yolo_animals = ['bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe']
        self.yolo_tools = ['bottle', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'chair', 'laptop', 
                          'mouse', 'keyboard', 'scissors', 'toothbrush', 'hair drier', 'phone', 'remote']

    def speak(self, text):
        """Text-to-speech announcement (non-blocking)"""
        if not self.tts_available:
            return
        
        def _speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"⚠ TTS error: {e}")
        
        if self.use_threading:
            threading.Thread(target=_speak, daemon=True).start()
        else:
            _speak()

    def detect_faces(self, frame):
        """Detect faces in frame with error handling"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            return faces
        except Exception as e:
            self._update_status(f"⚠ Face detection error: {e}", "warning")
            return np.array([])

    def detect_body_parts(self, frame):
        """Detect body parts (upper body, eyes)"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            bodies = self.body_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
            eyes = self.eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(20, 20))
            return bodies, eyes
        except Exception as e:
            self._update_status(f"⚠ Body detection error: {e}", "warning")
            return np.array([]), np.array([])

    def detect_objects_mobilenet(self, frame, confidence_threshold=0.5):
        """Detect objects using MobileNet-SSD"""
        if self.object_detector is None:
            return []
        
        try:
            (h, w) = frame.shape[:2]
            blob = cv2.dnn.blobFromImage(
                cv2.resize(frame, (300, 300)), 
                0.007843, 
                (300, 300), 
                127.5
            )
            self.object_detector.setInput(blob)
            detections = self.object_detector.forward()
            
            detected_objects = []
            for i in range(detections.shape[2]):
                confidence = detections[0, 0, i, 2]
                if confidence > confidence_threshold:
                    class_id = int(detections[0, 0, i, 1])
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (startX, startY, endX, endY) = box.astype("int")
                    
                    # Ensure box is within frame
                    startX, startY = max(0, startX), max(0, startY)
                    endX, endY = min(w, endX), min(h, endY)
                    
                    label = self.class_labels.get(class_id, 'unknown')
                    detected_objects.append({
                        'label': label,
                        'confidence': float(confidence),
                        'box': (startX, startY, endX, endY),
                        'class_id': class_id
                    })
            
            return detected_objects
        except Exception as e:
            self._update_status(f"⚠ MobileNet detection error: {e}", "warning")
            return []

    def detect_objects_yolo(self, frame, confidence_threshold=0.5, nms_threshold=0.4):
        """Detect objects using YOLO with NMS"""
        if not self.use_yolo or self.yolo_net is None:
            return []
        
        try:
            (h, w) = frame.shape[:2]
            blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
            self.yolo_net.setInput(blob)
            
            layer_names = self.yolo_net.getLayerNames()
            output_layers = [layer_names[i - 1] for i in self.yolo_net.getUnconnectedOutLayers()]
            outputs = self.yolo_net.forward(output_layers)
            
            boxes = []
            confidences = []
            class_ids = []
            
            for output in outputs:
                for detection in output:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    
                    if confidence > confidence_threshold:
                        center_x = int(detection[0] * w)
                        center_y = int(detection[1] * h)
                        width = int(detection[2] * w)
                        height = int(detection[3] * h)
                        
                        x = int(center_x - width / 2)
                        y = int(center_y - height / 2)
                        
                        boxes.append([x, y, width, height])
                        confidences.append(float(confidence))
                        class_ids.append(class_id)
            
            # Apply Non-Maximum Suppression
            indices = cv2.dnn.NMSBoxes(boxes, confidences, confidence_threshold, nms_threshold)
            
            detected_objects = []
            if len(indices) > 0:
                for i in indices.flatten():
                    x, y, width, height = boxes[i]
                    label = self.yolo_classes[class_ids[i]] if class_ids[i] < len(self.yolo_classes) else 'unknown'
                    
                    detected_objects.append({
                        'label': label,
                        'confidence': confidences[i],
                        'box': (x, y, x + width, y + height),
                        'class_id': class_ids[i]
                    })
            
            return detected_objects
        except Exception as e:
            self._update_status(f"⚠ YOLO detection error: {e}", "warning")
            return []

    def detect_objects(self, frame, confidence_threshold=0.5):
        """Unified object detection"""
        if self.use_yolo:
            return self.detect_objects_yolo(frame, confidence_threshold)
        else:
            return self.detect_objects_mobilenet(frame, confidence_threshold)

    def categorize_detections(self, objects):
        """Categorize detected objects"""
        categories = {
            'vehicles': [],
            'animals': [],
            'tools': [],
            'people': [],
            'other': []
        }
        
        vehicle_list = self.yolo_vehicles if self.use_yolo else self.vehicles
        animal_list = self.yolo_animals if self.use_yolo else self.animals
        tool_list = self.yolo_tools if self.use_yolo else self.tools
        
        for obj in objects:
            label = obj['label']
            if label in vehicle_list:
                categories['vehicles'].append(obj)
            elif label in animal_list:
                categories['animals'].append(obj)
            elif label in tool_list:
                categories['tools'].append(obj)
            elif label == 'person':
                categories['people'].append(obj)
            else:
                categories['other'].append(obj)
        
        return categories

    def announce_detections(self, categories, faces_count, bodies_count):
        """Announce detected objects via speech with cooldown"""
        current_time = time.time()
        announcements = []
        
        # Announce people/faces
        if faces_count > 0:
            key = 'faces'
            if key not in self.last_announced or (current_time - self.last_announced[key]) > self.announcement_cooldown:
                announcements.append(f"{faces_count} {'person' if faces_count == 1 else 'people'} detected")
                self.last_announced[key] = current_time
        
        # Announce vehicles
        if categories['vehicles']:
            vehicle_types = list(set([obj['label'] for obj in categories['vehicles']]))
            key = 'vehicles'
            if key not in self.last_announced or (current_time - self.last_announced[key]) > self.announcement_cooldown:
                announcements.append(f"Vehicles: {', '.join(vehicle_types)}")
                self.last_announced[key] = current_time
        
        # Announce animals
        if categories['animals']:
            animal_types = list(set([obj['label'] for obj in categories['animals']]))
            key = 'animals'
            if key not in self.last_announced or (current_time - self.last_announced[key]) > self.announcement_cooldown:
                announcements.append(f"Animals: {', '.join(animal_types)}")
                self.last_announced[key] = current_time
        
        # Speak announcements
        if announcements:
            self.speak(". ".join(announcements))

    def process_frame(self, frame, announce=False, detect_faces_flag=True, detect_objects_flag=True):
        """Process frame with configurable detection options"""
        faces = np.array([])
        bodies = np.array([])
        eyes = np.array([])
        objects = []
        categories = {'vehicles': [], 'animals': [], 'tools': [], 'people': [], 'other': []}
        
        if detect_faces_flag:
            faces = self.detect_faces(frame)
            bodies, eyes = self.detect_body_parts(frame)
        
        if detect_objects_flag:
            objects = self.detect_objects(frame)
            categories = self.categorize_detections(objects)
        
        if announce:
            self.announce_detections(categories, len(faces), len(bodies))
        
        # Track detection history
        self.detection_history.append({
            'timestamp': time.time(),
            'faces': len(faces),
            'objects': len(objects),
            'categories': {k: len(v) for k, v in categories.items()}
        })
        
        self.stats['total_detections'] += len(objects) + len(faces)
        
        return faces, bodies, eyes, objects, categories

    def draw_detections(self, frame, faces, bodies, eyes, objects, show_fps=True):
        """Draw bounding boxes and labels on frame"""
        # Draw faces
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
            cv2.putText(frame, 'Face', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        
        # Draw bodies (lighter boxes to avoid clutter)
        for (x, y, w, h) in bodies:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 1)
        
        # Draw eyes (small circles)
        for (x, y, w, h) in eyes:
            center = (x + w // 2, y + h // 2)
            cv2.circle(frame, center, w // 2, (0, 255, 255), 1)
        
        # Draw objects
        for obj in objects:
            (x1, y1, x2, y2) = obj['box']
            label = f"{obj['label']}: {obj['confidence']:.2f}"
            
            # Color based on category
            vehicle_list = self.yolo_vehicles if self.use_yolo else self.vehicles
            animal_list = self.yolo_animals if self.use_yolo else self.animals
            tool_list = self.yolo_tools if self.use_yolo else self.tools
            
            if obj['label'] in vehicle_list:
                color = (0, 0, 255)  # Red
            elif obj['label'] in animal_list:
                color = (255, 165, 0)  # Orange
            elif obj['label'] in tool_list:
                color = (255, 0, 255)  # Magenta
            elif obj['label'] == 'person':
                color = (0, 255, 0)  # Green
            else:
                color = (128, 128, 128)  # Gray
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Background for text
            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(frame, (x1, y1 - text_size[1] - 10), (x1 + text_size[0], y1), color, -1)
            cv2.putText(frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Show FPS
        if show_fps and self.fps_history:
            avg_fps = sum(self.fps_history) / len(self.fps_history)
            cv2.putText(frame, f"FPS: {avg_fps:.1f}", (10, frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return frame

    def perform_ocr(self, frame, region=None):
        """Perform OCR on frame or region"""
        if not self.ocr_available:
            self._update_status("❌ OCR not available (install pytesseract)", "error")
            return ""
        
        try:
            if region:
                x1, y1, x2, y2 = region
                roi = frame[y1:y2, x1:x2]
            else:
                roi = frame
            
            # Convert to grayscale
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            
            # Apply threshold
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            # Perform OCR
            text = self.pytesseract.image_to_string(thresh)
            
            return text.strip()
        except Exception as e:
            self._update_status(f"⚠ OCR error: {e}", "warning")
            return ""

    def capture_image(self, frame, filename=None):
        """Capture and save current frame"""
        if filename is None:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.jpg"
        
        try:
            cv2.imwrite(filename, frame)
            self._update_status(f"✓ Image saved: {filename}", "success")
            return filename
        except Exception as e:
            self._update_status(f"❌ Failed to save image: {e}", "error")
            return None

    def start_camera(self, announce_detections=True, camera_index=0, resolution=(640, 480)):
        """Start camera with real-time object detection"""
        try:
            cap = cv2.VideoCapture(camera_index)
            
            if not cap.isOpened():
                self._update_status(f"❌ Cannot open camera {camera_index}", "error")
                return
            
            # Set resolution
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution[0])
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution[1])
            
            self.camera_active = True
            self.stop_camera_flag = False
            frame_count = 0
            
            self._update_status("✓ Camera started. Press 'q' to quit, 'a' to toggle announcements, 'c' to capture", "success")
            
            while not self.stop_camera_flag:
                start_time = time.time()
                
                ret, frame = cap.read()
                if not ret:
                    self._update_status("⚠ Failed to read frame", "warning")
                    break
                
                frame_count += 1
                self.stats['total_frames'] += 1
                
                # Process every 30 frames for announcements
                announce = announce_detections and (frame_count % 30 == 0)
                
                faces, bodies, eyes, objects, categories = self.process_frame(frame, announce)
                frame = self.draw_detections(frame, faces, bodies, eyes, objects)
                
                # Display statistics
                stats_text = (f"Faces: {len(faces)} | Objects: {len(objects)} | "
                            f"Vehicles: {len(categories['vehicles'])} | Animals: {len(categories['animals'])}")
                cv2.putText(frame, stats_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.6, (255, 255, 255), 2, cv2.LINE_AA)
                
                cv2.imshow('Computer Vision Assistant', frame)
                
                # Calculate FPS
                elapsed = time.time() - start_time
                fps = 1.0 / elapsed if elapsed > 0 else 0
                self.fps_history.append(fps)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('a'):
                    announce_detections = not announce_detections
                    status = "ON" if announce_detections else "OFF"
                    self._update_status(f"Announcements: {status}", "info")
                elif key == ord('c'):
                    self.capture_image(frame)
                elif key == ord('s'):
                    self.print_statistics()
            
            cap.release()
            cv2.destroyAllWindows()
            self.camera_active = False
            self._update_status("✓ Camera stopped", "success")
            
        except Exception as e:
            self._update_status(f"❌ Camera error: {e}", "error")
            self.camera_active = False

    def stop_camera(self):
        """Stop camera feed"""
        self.stop_camera_flag = True
        self._update_status("🛑 Stopping camera...", "info")

    def start_camera_background(self, announce_detections=True, camera_index=0):
        """Start camera in background thread"""
        if self.camera_active:
            self._update_status("⚠ Camera already running", "warning")
            return
        
        self.camera_thread = threading.Thread(
            target=self.start_camera,
            args=(announce_detections, camera_index),
            daemon=True
        )
        self.camera_thread.start()

    def print_statistics(self):
        """Print detection statistics"""
        print("\n" + "="*50)
        print("📊 COMPUTER VISION STATISTICS")
        print("="*50)
        print(f"Total Frames Processed: {self.stats['total_frames']}")
        print(f"Total Detections: {self.stats['total_detections']}")
        if self.fps_history:
            avg_fps = sum(self.fps_history) / len(self.fps_history)
            print(f"Average FPS: {avg_fps:.2f}")
        print(f"Detection Model: {'YOLO' if self.use_yolo else 'MobileNet-SSD'}")
        print(f"TTS Available: {self.tts_available}")
        print(f"OCR Available: {self.ocr_available}")
        print("="*50 + "\n")

    def initialize(self):
        """Initialize method for compatibility with main.py"""
        self.print_statistics()
        self._update_status("✓ Computer Vision Assistant initialized", "success")


# Example usage
if __name__ == "__main__":
    def status_callback(message, status_type):
        print(f"[{status_type.upper()}] {message}")
    
    assistant = ComputerVisionAssistant(callback=status_callback)
    assistant.initialize()
    assistant.start_camera(announce_detections=True)