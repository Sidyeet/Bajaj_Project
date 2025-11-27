try:
    import cv2
    import numpy as np
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False
    # Mock numpy for type hinting if needed, or just ignore
    class MockNp:
        ndarray = Any = object
    np = MockNp()

def deskew_image(image):
    """
    Corrects the skew of an image using Hough Line Transform.
    """
    if not HAS_DEPS:
        return image

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)

    if lines is not None:
        angles = []
        for rho, theta in lines[:, 0]:
            angle = (theta * 180 / np.pi) - 90
            angles.append(angle)
        
        median_angle = np.median(angles)
        
        # Rotate image
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return rotated
    
    return image

def adaptive_binarization(image):
    """
    Applies adaptive thresholding to handle uneven lighting and shadows.
    """
    if not HAS_DEPS:
        return image

    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
        
    # Adaptive Gaussian Thresholding
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    
    # Denoise
    kernel = np.ones((1, 1), np.uint8)
    opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    
    return opened

def preprocess_pipeline(image_bytes: bytes):
    """
    Full preprocessing pipeline: Decode -> Deskew -> Binarize.
    """
    if not HAS_DEPS:
        print("WARNING: OpenCV/Numpy not installed. Skipping preprocessing.")
        return None

    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    deskewed = deskew_image(image)
    processed = adaptive_binarization(deskewed)
    
    return processed
