"""
Module 3 & 4: Plant Infection Detection & Infected Region Segmentation
Applies traditional OpenCV HSV color thresholding, binary masking, morphological operations,
and contour detection to identify and segment infected plant regions (chlorosis, necrosis, rust, blight).
Ensures detection is strictly bounded within the segmented leaf mask.
"""

import cv2
import numpy as np

def detect_infected_regions(
    bgr_img: np.ndarray,
    hsv_img: np.ndarray,
    leaf_mask: np.ndarray,
    hsv_ranges: dict = None,
    min_spot_area: int = 12
) -> dict:
    """
    Detects discolored diseased leaf patches (brown rust, yellow chlorosis, dark necrosis).
    
    Parameters:
        bgr_img: Preprocessed BGR image.
        hsv_img: Preprocessed HSV image.
        leaf_mask: Binary mask of the leaf (255 for leaf pixels, 0 for background).
        hsv_ranges: Optional custom dictionary of HSV lower and upper bounds.
        min_spot_area: Minimum area in pixels to retain a diseased lesion (filters single-pixel noise).
        
    Returns:
        dict containing:
            - 'infection_mask': Raw combined binary infection mask (uint8, 0/255)
            - 'cleaned_mask': Morphologically filtered binary mask
            - 'healthy_mask': Binary mask of healthy leaf regions
            - 'contours': List of detected disease spot contours
            - 'bounding_boxes': List of (x, y, w, h, area) for each lesion
            - 'num_patches': Total count of distinct infected lesions
            - 'highlighted_img': Original image with infected regions tinted red and boxed
    """
    if leaf_mask is None or cv2.countNonZero(leaf_mask) == 0:
        h, w = bgr_img.shape[:2]
        empty_mask = np.zeros((h, w), dtype=np.uint8)
        return {
            'infection_mask': empty_mask,
            'cleaned_mask': empty_mask,
            'healthy_mask': empty_mask,
            'contours': [],
            'bounding_boxes': [],
            'num_patches': 0,
            'highlighted_img': bgr_img.copy()
        }

    # Standard default HSV ranges for plant foliar diseases:
    # 1. Yellow Chlorosis (Early stage / nutrient deficiency / viral halo): Hue 18 to 36
    # 2. Brown Rust / Anthracnose / Necrosis (Fungal & bacterial blight): Hue 5 to 22, Medium Saturation
    # 3. Dark Necrotic Blight / Dry lesions: Hue 0 to 180, Low Value (V: 15 to 70)
    if hsv_ranges is None:
        hsv_ranges = {
            'yellow_chlorosis': (np.array([18, 45, 90], dtype=np.uint8), np.array([36, 255, 255], dtype=np.uint8)),
            'brown_necrosis': (np.array([4, 45, 30], dtype=np.uint8), np.array([22, 255, 190], dtype=np.uint8)),
            'dark_lesion': (np.array([0, 20, 15], dtype=np.uint8), np.array([180, 255, 75], dtype=np.uint8))
        }

    # Compute masks for each symptom type
    mask_yellow = cv2.inRange(hsv_img, hsv_ranges['yellow_chlorosis'][0], hsv_ranges['yellow_chlorosis'][1])
    mask_brown = cv2.inRange(hsv_img, hsv_ranges['brown_necrosis'][0], hsv_ranges['brown_necrosis'][1])
    mask_dark = cv2.inRange(hsv_img, hsv_ranges['dark_lesion'][0], hsv_ranges['dark_lesion'][1])

    # Combine all disease symptom masks
    raw_infection_mask = cv2.bitwise_or(mask_yellow, mask_brown)
    raw_infection_mask = cv2.bitwise_or(raw_infection_mask, mask_dark)

    # CRITICAL: Restrict infection mask strictly to the detected leaf area
    raw_infection_mask = cv2.bitwise_and(raw_infection_mask, leaf_mask)

    # Exclude distinctly healthy green tissue from infection mask
    # Healthy green foliage: Hue 36 to 88, Saturation >= 45, Value >= 45
    lower_green = np.array([36, 45, 45], dtype=np.uint8)
    upper_green = np.array([88, 255, 255], dtype=np.uint8)
    healthy_green_mask = cv2.inRange(hsv_img, lower_green, upper_green)
    healthy_green_mask = cv2.bitwise_and(healthy_green_mask, leaf_mask)
    
    # Remove healthy green pixels from raw infection mask
    raw_infection_mask = cv2.bitwise_and(raw_infection_mask, cv2.bitwise_not(healthy_green_mask))

    # Morphological Operations to refine the infection mask:
    # 1. Opening: Removes isolated stray noise pixels
    kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    cleaned_mask = cv2.morphologyEx(raw_infection_mask, cv2.MORPH_OPEN, kernel_open, iterations=1)

    # 2. Closing: Bridges closely adjacent diseased pixels into coherent patches
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned_mask = cv2.morphologyEx(cleaned_mask, cv2.MORPH_CLOSE, kernel_close, iterations=2)

    # Ensure still bounded by leaf
    cleaned_mask = cv2.bitwise_and(cleaned_mask, leaf_mask)

    # Derive Healthy Mask = Leaf Mask - Cleaned Infection Mask
    healthy_mask = cv2.bitwise_and(leaf_mask, cv2.bitwise_not(cleaned_mask))

    # Contour Detection to identify individual infection patches
    contours, _ = cv2.findContours(cleaned_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    valid_contours = []
    bounding_boxes = []
    filtered_mask = np.zeros_like(cleaned_mask)

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_spot_area:
            valid_contours.append(cnt)
            x, y, w, h = cv2.boundingRect(cnt)
            bounding_boxes.append((x, y, w, h, int(area)))
            cv2.drawContours(filtered_mask, [cnt], -1, 255, thickness=cv2.FILLED)

    # Create visual highlighted image
    highlighted_img = bgr_img.copy()
    
    # 1. Red tint overlay on infected pixels: Alpha blend (60% red, 40% original)
    overlay = highlighted_img.copy()
    overlay[filtered_mask == 255] = [20, 20, 230] # Bright Red in BGR
    cv2.addWeighted(overlay, 0.65, highlighted_img, 0.35, 0, highlighted_img)

    # 2. Draw bounding boxes and labels around detected lesions
    for i, (bx, by, bw, bh, b_area) in enumerate(bounding_boxes):
        # Bounding box in vibrant yellow-orange (BGR: 0, 180, 255)
        cv2.rectangle(highlighted_img, (bx, by), (bx + bw, by + bh), (0, 180, 255), 2)
        # Small patch index tag
        tag = f"P{i+1}"
        cv2.putText(highlighted_img, tag, (bx, max(12, by - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1, cv2.LINE_AA)

    # 3. Draw subtle green perimeter contour around healthy leaf border
    leaf_contours, _ = cv2.findContours(leaf_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(highlighted_img, leaf_contours, -1, (46, 125, 50), 2)

    return {
        'infection_mask': filtered_mask,
        'cleaned_mask': filtered_mask,
        'healthy_mask': healthy_mask,
        'contours': valid_contours,
        'bounding_boxes': bounding_boxes,
        'num_patches': len(valid_contours),
        'highlighted_img': highlighted_img
    }
