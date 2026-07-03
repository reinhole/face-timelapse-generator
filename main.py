import os
import cv2
from moviepy import ImageClip, concatenate_videoclips
from datetime import datetime
import exifread
from face_aligner import FaceAligner

# Paths
# BASE_DIR is the project root, i.e. the directory that contains this "Programm" folder.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(BASE_DIR, "original_Photos")
OUTPUT_DIR = os.path.join(BASE_DIR, "centered_Photos")
VIDEO_DIR = os.path.join(BASE_DIR, "final_video")
VIDEO_OUTPUT = os.path.join(VIDEO_DIR, "timelapse_centered_v1.mp4")

# Ensure directories exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(VIDEO_DIR, exist_ok=True)

def get_image_datetime(path):
    try:
        with open(path, 'rb') as f:
            tags = exifread.process_file(f, details=False, stop_tag='EXIF DateTimeOriginal')
            if 'EXIF DateTimeOriginal' in tags:
                value = str(tags['EXIF DateTimeOriginal'])
                # EXIF format: 'YYYY:MM:DD HH:MM:SS'
                # Handle cases where EXIF data might have a trailing space or null byte
                value = value.strip().strip('\x00')
                return datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
    except Exception as e:
        print(f"Error reading EXIF from {path}: {e}")
        pass
    
    # Fallback to creation time
    return datetime.fromtimestamp(os.path.getctime(path))

def main():
    print("Starting Face Timelapse Generator...")
    
    # 1. Initialize FaceAligner
    try:
        aligner = FaceAligner()
        print("FaceAligner initialized.")
    except Exception as e:
        print(f"Failed to initialize FaceAligner: {e}")
        return

    # 2. Rename original photos
    print("Checking for photos to rename based on EXIF date...")
    renamed_count = 0
    image_files = []
    
    for filename in os.listdir(INPUT_DIR):
        # Skip non-images and macOS AppleDouble metadata files (._*, created on exFAT drives)
        if filename.startswith('._') or not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.heic', '.heif')):
            continue
            
        src_path = os.path.join(INPUT_DIR, filename)
        
        # Check if already renamed (looks like YYYY-MM-DD_HH-MM-SS)
        # Simple check: length is at least 19 and has hyphens/underscores
        if len(filename) >= 19 and filename[4] == '-' and filename[7] == '-':
            image_files.append(filename)
            continue
            
        dt = get_image_datetime(src_path)
        
        # Preserve extension
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.jpeg':
            ext = '.jpg' # Normalize
            
        # Create new filename: YYYY-MM-DD_HH-MM-SS.jpg
        new_filename = dt.strftime('%Y-%m-%d_%H-%M-%S') + ext
        dst_path = os.path.join(INPUT_DIR, new_filename)
        
        # Handle duplicate timestamps (e.g. burst photos)
        counter = 1
        while os.path.exists(dst_path) and src_path != dst_path:
            new_filename = dt.strftime('%Y-%m-%d_%H-%M-%S') + f"_{counter}" + ext
            dst_path = os.path.join(INPUT_DIR, new_filename)
            counter += 1
            
        if src_path != dst_path:
            os.rename(src_path, dst_path)
            renamed_count += 1
            image_files.append(new_filename)
        else:
            image_files.append(str(filename)) # Ensure string even if it was path-like
            
    if renamed_count > 0:
        print(f"Renamed {renamed_count} photos.")
    
    # Sort by filename
    print(f"Found {len(image_files)} images. Sorting by filename...")
    sorted_files = sorted(image_files)
    
    processed_images = []
    
    # 3. Process images
    print("Processing images (Face Detection & Alignment)...")
    for i, filename in enumerate(sorted_files):
        src_path = os.path.join(INPUT_DIR, filename)
        # Aligned output is always JPG (cv2 cannot write HEIC); the source keeps
        # its real extension so the correct decoder is chosen when reading it.
        base = os.path.splitext(filename)[0]
        dst_path = os.path.join(OUTPUT_DIR, f"centered_{base}.jpg")
        
        if os.path.exists(dst_path):
            # Skip if already processed? Or check size?
            # For now, let's assume if it exists, use it.
            # print(f"Skipping {filename}, already exists.")
            processed_images.append(dst_path)
            continue
            
        print(f"[{i+1}/{len(sorted_files)}] Aligning {filename}...")
        try:
            aligned = aligner.align(src_path, dst_path)
            if aligned is not None:
                processed_images.append(dst_path)
            else:
                print(f"Warning: Could not align {filename} (no face?). Skipping.")
        except Exception as e:
            print(f"Error processing {filename}: {e}")

    # 4. Generate Video
    if not processed_images:
        print("No images processed successfully. Exiting.")
        return

    print(f"Generating video from {len(processed_images)} images...")
    
    fps = 20
    first_image = cv2.imread(processed_images[0])
    if first_image is None:
        print("Error reading first image.")
        return
        
    height, width, _ = first_image.shape
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video = cv2.VideoWriter(VIDEO_OUTPUT, fourcc, fps, (width, height))
    
    for i, img_path in enumerate(processed_images):
        img = cv2.imread(img_path)
        if img is not None:
            video.write(img)
        if (i+1) % 50 == 0:
            print(f"Added {i+1} frames to video...")
            
    video.release()
    print(f"Video saved to {VIDEO_OUTPUT}")

if __name__ == "__main__":
    main()
