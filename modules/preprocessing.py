"""
Module 2: Image Preprocessing
Handles image resizing, noise removal (Gaussian / Median), color space conversions (HSV, LAB, Grayscale),
and optional contrast enhancement (CLAHE).
"""

import cv2
import numpy as np

def resize_image(image: np.ndarray, target_width: int = 500, target_height: int = 500, keep_aspect_ratio: bool = True) -> np.ndarray:
    """
    Resizes an image to standardized dimensions.
    
    Parameters:
        image: Input image (BGR or RGB np.ndarray).
        target_width: Desired target width in pixels.
        target_height: Desired target height in pixels.
        keep_aspect_ratio: If True, preserves aspect ratio and pads with neutral light color.
        
    Returns:
        Resized image as np.ndarray.
    """
    if image is None:
        raise ValueError("Input image to resize_image is None.")
        
    h, w = image.shape[:2]
    if not keep_aspect_ratio:
        return cv2.resize(image, (target_width, target_height), interpolation=cv2.INTER_AREA)

    # Scale preserving aspect ratio
    scale = min(target_width / w, target_height / h)
    nw, nh = int(w * scale), int(h * scale)
    resized = cv2.resize(image, (nw, nh), interpolation=cv2.INTER_AREA)

    # Canvas with neutral background
    channels = 1 if len(image.shape) == 2 else image.shape[2]
    if channels == 1:
        canvas = np.full((target_height, target_width), 245, dtype=np.uint8)
    else:
        canvas = np.full((target_height, target_width, channels), 245, dtype=np.uint8)

    # Center image on canvas
    x_offset = (target_width - nw) // 2
    y_offset = (target_height - nh) // 2
    canvas[y_offset:y_offset + nh, x_offset:x_offset + nw] = resized
    return canvas

def remove_noise(image: np.ndarray, method: str = "gaussian", kernel_size: int = 5) -> np.ndarray:
    """
    Removes high-frequency noise from the image.
    
    Parameters:
        image: Input image.
        method: 'gaussian' (cv2.GaussianBlur) or 'median' (cv2.medianBlur).
        kernel_size: Odd integer kernel size (e.g., 3, 5, 7).
        
    Returns:
        Denoised image.
    """
    if kernel_size % 2 == 0:
        kernel_size += 1 # Ensure odd kernel size
        
    if method.lower() == "median":
        return cv2.medianBlur(image, kernel_size)
    else: # Default to Gaussian
        return cv2.GaussianBlur(image, (kernel_size, kernel_size), sigmaX=0)

def enhance_contrast(image: np.ndarray, clip_limit: float = 2.0, tile_grid_size: tuple = (8, 8)) -> np.ndarray:
    """
    Applies CLAHE (Contrast Limited Adaptive Histogram Equalization) to the Luminance channel in LAB color space.
    Enhances subtle lesion textures without blowing out leaf highlights.
    
    Parameters:
        image: Input BGR image.
        clip_limit: Threshold for contrast limiting.
        tile_grid_size: Size of grid for histogram equalization.
        
    Returns:
        Contrast-enhanced BGR image.
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
    l_enhanced = clahe.apply(l)
    
    enhanced_lab = cv2.merge((l_enhanced, a, b))
    return cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

def preprocess_pipeline(
    image: np.ndarray,
    target_size: tuple = (500, 500),
    filter_type: str = "gaussian",
    kernel_size: int = 5,
    apply_enhancement: bool = True
) -> dict:
    """
    Executes the full preprocessing pipeline on an input BGR image.
    
    Returns:
        dict containing:
            - 'original': standardized BGR image
            - 'denoised': smoothed BGR image
            - 'enhanced': enhanced BGR image (or denoised if skipped)
            - 'hsv': HSV representation
            - 'rgb': RGB representation for Matplotlib/Streamlit display
            - 'gray': grayscale representation
    """
    if image is None:
        raise ValueError("Image could not be loaded or is None.")

    # 1. Standardize size
    resized = resize_image(image, target_size[0], target_size[1], keep_aspect_ratio=True)
    
    # 2. Denoise
    denoised = remove_noise(resized, method=filter_type, kernel_size=kernel_size)
    
    # 3. Enhance
    enhanced = enhance_contrast(denoised) if apply_enhancement else denoised
    
    # 4. Color space conversions
    hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)
    rgb = cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(enhanced, cv2.COLOR_BGR2GRAY)
    
    return {
        'original': resized,
        'denoised': denoised,
        'enhanced': enhanced,
        'hsv': hsv,
        'rgb': rgb,
        'gray': gray
    }
