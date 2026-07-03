import cv2
import sys
from unittest.mock import MagicMock

# Mock matplotlib to avoid font cache hang on macOS
sys.modules["matplotlib"] = MagicMock()
sys.modules["matplotlib.pyplot"] = MagicMock()
sys.modules["matplotlib.animation"] = MagicMock()

import numpy as np
import os
import pillow_heif
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def read_image(image_path):
    """Read an image as a BGR numpy array (cv2 convention).

    cv2.imread cannot decode HEIC/HEIF (Apple's default iPhone format), so those
    are read via pillow-heif and converted to BGR. Everything else goes through
    cv2.imread unchanged.
    """
    ext = os.path.splitext(image_path)[1].lower()
    if ext in ('.heic', '.heif'):
        heif = pillow_heif.read_heif(image_path)
        rgb = np.asarray(heif)  # (H, W, 3) RGB, or (H, W, 4) RGBA
        if rgb.ndim == 3 and rgb.shape[2] == 4:
            return cv2.cvtColor(rgb, cv2.COLOR_RGBA2BGR)
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return cv2.imread(image_path)

class FaceAligner:
    def __init__(self, target_size=(1080, 1920), face_width_ratio=0.3):
        self.target_size = target_size
        
        # Initialize Face Landmarker
        base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=1
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)
        
        self.LEFT_EYE_INDEX = 468
        self.RIGHT_EYE_INDEX = 473
        
        self.left_eye_desired_pct = (0.35, 0.4) 

    def get_landmarks(self, image_rgb):
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        detection_result = self.detector.detect(mp_image)
        if not detection_result.face_landmarks:
            return None
        return detection_result.face_landmarks[0]

    def align(self, image_path, output_path=None):
        image = read_image(image_path)
        if image is None:
            return None
            
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        landmarks = self.get_landmarks(image_rgb)
        
        if not landmarks:
            print(f"No face detected in {image_path}")
            return None

        h, w, _ = image.shape
        
        left_eye = landmarks[self.LEFT_EYE_INDEX]
        right_eye = landmarks[self.RIGHT_EYE_INDEX]
        
        left_eye_pt = np.array([left_eye.x * w, left_eye.y * h])
        right_eye_pt = np.array([right_eye.x * w, right_eye.y * h])
        
        dY = right_eye_pt[1] - left_eye_pt[1]
        dX = right_eye_pt[0] - left_eye_pt[0]
        angle = np.degrees(np.arctan2(dY, dX))
        
        dist = np.sqrt((dX ** 2) + (dY ** 2))
        
        output_w, output_h = self.target_size
        
        desired_dist = (1.0 - 2 * self.left_eye_desired_pct[0]) * output_w
        scale = desired_dist / dist
        
        eyes_center = ((left_eye_pt[0] + right_eye_pt[0]) // 2, (left_eye_pt[1] + right_eye_pt[1]) // 2)
        
        M = cv2.getRotationMatrix2D(eyes_center, angle, scale)
        
        tX = output_w * 0.5
        tY = output_h * self.left_eye_desired_pct[1]
        
        M[0, 2] += (tX - eyes_center[0])
        M[1, 2] += (tY - eyes_center[1])
        
        aligned_face = cv2.warpAffine(image, M, (output_w, output_h), flags=cv2.INTER_CUBIC)
        
        if output_path:
            cv2.imwrite(output_path, aligned_face)
            
        return aligned_face

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python face_aligner.py <image_path>")
        sys.exit(1)
        
    aligner = FaceAligner()
    res = aligner.align(sys.argv[1], "test_output.jpg")
    if res is not None:
        print("Aligned image saved to test_output.jpg")
