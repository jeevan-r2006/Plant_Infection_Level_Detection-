"""
Module: Leaf Segmentation
Isolates the plant leaf from varied backgrounds (neutral grey PlantVillage lab sheets,
light/white paper, or dark backgrounds).
Combines Excess Green Index (ExG), HSV plant color thresholding, and morphological contour isolation.
Generates an accurate binary leaf mask so that subsequent infection analysis is strictly bounded
within the leaf perimeter, preventing false positives from background clutter.
"""

import cv2
import numpy as np

def segment_leaf_from_background(
    bgr_img: np.ndarray,
    hsv_img: np.ndarray,
    method: str = "adaptive_color_otsu",
    min_leaf_area_ratio: float = 0.05
) -> tuple[np.ndarray, np.ndarray, list]:
    """
    Extracts the leaf boundary from the image and creates a binary mask.
    
    Parameters:
        bgr_img: Preprocessed BGR image.
        hsv_img: Preprocessed HSV image.
        method: 'adaptive_color_otsu', 'color_threshold', or 'otsu'.
        min_leaf_area_ratio: Minimum fraction of total image area to qualify as leaf.
        
    Returns:
        leaf_mask: Binary mask (uint8, 0 or 255) where 255 indicates leaf pixels.
        leaf_isolated: BGR image with background masked out (black or transparent).
        leaf_contours: Contours corresponding to the detected leaf blade.
    """
    h, w = bgr_img.shape[:2]
    total_pixels = h * w
    
    # 1. Excess Green Index (ExG):
    # ExG = 2*G - R - B
    # Plant foliage (healthy & chlorotic) produces positive ExG values,
    # whereas neutral grey, black, or white backgrounds (R ≈ G ≈ B) produce ExG <= 0.
    b, g, r = cv2.split(bgr_img.astype(np.int16))
    exg = 2 * g - r - b
    exg_mask = (exg > 6).astype(np.uint8) * 255

    # 2. Plant Foliage & Disease Tissue Color Mask in HSV:
    # Captures healthy green tissue (Hue 25-95) and chlorotic/yellow/brown diseased tissue (Hue 8-25 with saturation)
    # Neutral backgrounds have very low saturation (S < 25)
    s_channel = hsv_img[:, :, 1]
    v_channel = hsv_img[:, :, 2]
    
    # Broad foliage & symptom range: Hue 8-95, Saturation >= 28, Value >= 25
    lower_plant_color = np.array([8, 28, 25], dtype=np.uint8)
    upper_plant_color = np.array([95, 255, 255], dtype=np.uint8)
    color_mask = cv2.inRange(hsv_img, lower_plant_color, upper_plant_color)
    
    # Also include darker necrotic/brown tissue if it has sufficient saturation
    lower_brown = np.array([4, 30, 20], dtype=np.uint8)
    upper_brown = np.array([24, 255, 180], dtype=np.uint8)
    brown_mask = cv2.inRange(hsv_img, lower_brown, upper_brown)
    
    # Combined chromatic plant mask
    chromatic_mask = cv2.bitwise_or(exg_mask, color_mask)
    chromatic_mask = cv2.bitwise_or(chromatic_mask, brown_mask)

    # 3. Otsu Thresholding (as auxiliary fallback for high-contrast white/light backgrounds)
    gray = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)
    blurred_gray = cv2.GaussianBlur(gray, (7, 7), 0)
    
    # Check if background is predominantly bright white paper/sheet
    corners = [gray[0, 0], gray[0, -1], gray[-1, 0], gray[-1, -1]]
    corner_mean = np.mean(corners)
    
    if corner_mean > 200:
        # High-brightness white background
        _, otsu_mask = cv2.threshold(blurred_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        combined_mask = cv2.bitwise_and(chromatic_mask, otsu_mask)
    elif corner_mean < 40:
        # Very dark / black background
        _, otsu_mask = cv2.threshold(blurred_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        combined_mask = cv2.bitwise_and(chromatic_mask, otsu_mask)
    else:
        # Neutral grey PlantVillage background or natural scene
        combined_mask = chromatic_mask

    # Morphological cleaning:
    # 1. Opening to eliminate small detached noise dust/speckles
    kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    clean_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel_open, iterations=2)
    
    # 2. Closing to bridge small gaps and smooth leaf border
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    clean_mask = cv2.morphologyEx(clean_mask, cv2.MORPH_CLOSE, kernel_close, iterations=3)

    # Find external contours to isolate the principal leaf blade
    contours, _ = cv2.findContours(clean_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    final_mask = np.zeros((h, w), dtype=np.uint8)
    selected_contours = []
    
    if contours:
        sorted_contours = sorted(contours, key=cv2.contourArea, reverse=True)
        largest_area = cv2.contourArea(sorted_contours[0])
        
        # Keep significant leaf contours
        min_area = max(largest_area * 0.15, total_pixels * min_leaf_area_ratio)
        for cnt in sorted_contours:
            if cv2.contourArea(cnt) >= min_area:
                selected_contours.append(cnt)
                cv2.drawContours(final_mask, [cnt], -1, 255, thickness=cv2.FILLED)

    # Fallback if no contours matched
    if cv2.countNonZero(final_mask) == 0 and contours:
        selected_contours = [contours[0]]
        cv2.drawContours(final_mask, [contours[0]], -1, 255, thickness=cv2.FILLED)

    # Fill internal holes inside the leaf contour
    contours_internal, _ = cv2.findContours(final_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    final_filled_mask = np.zeros((h, w), dtype=np.uint8)
    if contours_internal:
        cv2.drawContours(final_filled_mask, contours_internal, -1, 255, thickness=cv2.FILLED)
    else:
        final_filled_mask = final_mask

    # Cut out leaf from original image
    leaf_isolated = cv2.bitwise_and(bgr_img, bgr_img, mask=final_filled_mask)

    return final_filled_mask, leaf_isolated, selected_contours
