"""
Stage 2 CEP Extension: Shadow-, Complex-Background-, and Overlap-Robust Segmentation
Maintains Stage 1 modules untouched as the baseline and implements two alternative
classical FCV pipelines for comparative CEP investigation (SIH25015):
  - Alternative A: ExG-Otsu + Chromatic-HSV (luminance-decoupled lesion thresholding)
  - Alternative B (Selected CEP Method): Illumination-Normalized LAB + ExGR + Watershed Segmentation

Addresses FCV CEP challenges:
  1. Cast shadows & low illumination (luminance normalization + LAB opponent channels)
  2. Complex soil/textured backgrounds (ExGR + LAB a* channel separation + hole filling)
  3. Overlapping leaves (distance-transform marker-controlled watershed)
"""

import cv2
import numpy as np


def _normalize_illumination_lab(bgr_img: np.ndarray, sigma: float = 35.0) -> np.ndarray:
    """
    Divides LAB L-channel by a smooth Gaussian illumination estimate (Retinex-style
    homomorphic normalization) to flatten uneven cast shadows without distorting hue/chroma,
    followed by mild CLAHE.
    """
    lab = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2LAB).astype(np.float32)
    l_ch, a_ch, b_ch = cv2.split(lab)

    # Estimate low-frequency illumination field
    illum = cv2.GaussianBlur(l_ch, (0, 0), sigmaX=sigma, sigmaY=sigma)
    illum = np.maximum(illum, 12.0)

    # Reflectance normalization centered around mid-luminance (135)
    l_norm = np.clip((l_ch / illum) * 135.0, 0, 255).astype(np.uint8)
    clahe = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8))
    l_eq = clahe.apply(l_norm)

    merged = cv2.merge((l_eq, a_ch.astype(np.uint8), b_ch.astype(np.uint8)))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def segment_leaf_alternative_a(bgr_img: np.ndarray, hsv_img: np.ndarray, min_leaf_area_ratio: float = 0.04):
    """
    Alternative A Leaf Segmentation:
    Uses Excess Green (ExG = 2G - R - B) with Otsu thresholding + green-yellow HSV mask,
    WITHOUT unconditionally OR-ing brown background hues into the leaf mask.
    Internal holes (brown necrotic lesions inside the leaf) are recovered via contour filling.
    """
    h, w = bgr_img.shape[:2]
    total_pixels = h * w

    b, g, r = cv2.split(bgr_img.astype(np.float32))
    exg = 2.0 * g - r - b
    exg_u8 = np.clip((exg - exg.min()) / (exg.max() - exg.min() + 1e-6) * 255.0, 0, 255).astype(np.uint8)
    _, otsu_exg = cv2.threshold(exg_u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Require positive vegetation dominance (ExG > 4) AND green/chlorotic foliage hue
    pos_exg = (exg > 4.0).astype(np.uint8) * 255
    foliage_hsv = cv2.inRange(hsv_img, np.array([15, 25, 25], dtype=np.uint8), np.array([95, 255, 255], dtype=np.uint8))

    combined = cv2.bitwise_and(cv2.bitwise_or(otsu_exg, foliage_hsv), pos_exg)
    # Allow high-saturation yellow chlorotic tissue inside canopy
    chlorotic = cv2.inRange(hsv_img, np.array([14, 45, 50], dtype=np.uint8), np.array([35, 255, 255], dtype=np.uint8))
    combined = cv2.bitwise_or(combined, chlorotic)

    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    clean = cv2.morphologyEx(combined, cv2.MORPH_OPEN, k_open, iterations=2)
    clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, k_close, iterations=3)

    contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    leaf_mask = np.zeros((h, w), dtype=np.uint8)
    kept = []
    if contours:
        sorted_c = sorted(contours, key=cv2.contourArea, reverse=True)
        largest = cv2.contourArea(sorted_c[0])
        min_a = max(largest * 0.15, total_pixels * min_leaf_area_ratio)
        for cnt in sorted_c:
            if cv2.contourArea(cnt) >= min_a:
                kept.append(cnt)
                cv2.drawContours(leaf_mask, [cnt], -1, 255, thickness=cv2.FILLED)

    leaf_isolated = cv2.bitwise_and(bgr_img, bgr_img, mask=leaf_mask)
    return leaf_mask, leaf_isolated, kept


def detect_infected_alternative_a(bgr_img: np.ndarray, hsv_img: np.ndarray, leaf_mask: np.ndarray, min_spot_area: int = 15):
    """
    Alternative A Lesion Detection:
    Drops the luminance-only dark_lesion rule (V in [15, 75]) that causes shadow false positives,
    requiring chromatic saturation (S >= 50) for yellow chlorosis and brown necrosis.
    """
    if leaf_mask is None or cv2.countNonZero(leaf_mask) == 0:
        h, w = bgr_img.shape[:2]
        empty = np.zeros((h, w), dtype=np.uint8)
        return {'cleaned_mask': empty, 'healthy_mask': empty, 'bounding_boxes': [], 'num_patches': 0}

    mask_yellow = cv2.inRange(hsv_img, np.array([17, 50, 75], dtype=np.uint8), np.array([35, 255, 255], dtype=np.uint8))
    mask_brown = cv2.inRange(hsv_img, np.array([2, 50, 25], dtype=np.uint8), np.array([22, 255, 195], dtype=np.uint8))
    raw_inf = cv2.bitwise_and(cv2.bitwise_or(mask_yellow, mask_brown), leaf_mask)

    healthy_green = cv2.inRange(hsv_img, np.array([35, 35, 35], dtype=np.uint8), np.array([92, 255, 255], dtype=np.uint8))
    raw_inf = cv2.bitwise_and(raw_inf, cv2.bitwise_not(healthy_green))

    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(raw_inf, cv2.MORPH_OPEN, k_open, iterations=1)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, k_close, iterations=2)
    cleaned = cv2.bitwise_and(cleaned, leaf_mask)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filtered = np.zeros_like(cleaned)
    bboxes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_spot_area:
            x, y, bw, bh = cv2.boundingRect(cnt)
            bboxes.append((x, y, bw, bh, int(area)))
            cv2.drawContours(filtered, [cnt], -1, 255, thickness=cv2.FILLED)

    healthy_mask = cv2.bitwise_and(leaf_mask, cv2.bitwise_not(filtered))
    return {'cleaned_mask': filtered, 'healthy_mask': healthy_mask, 'bounding_boxes': bboxes, 'num_patches': len(bboxes)}


def segment_leaf_cep_robust(bgr_img: np.ndarray, min_leaf_area_ratio: float = 0.04):
    """
    Alternative B (Selected CEP Method) Leaf Segmentation:
    1. Homomorphic LAB illumination normalization suppresses cast shadows.
    2. Combines Excess Green minus Excess Red (ExGR = 3G - 2.4R - B) with LAB a*
       opponent green-red thresholding to reject soil, mulch, and neutral clutter.
    3. Applies distance-transform marker-controlled watershed to split overlapping leaves
       along shadowed boundaries while filling internal necrotic holes.
    """
    h, w = bgr_img.shape[:2]
    total_pixels = h * w

    norm_bgr = _normalize_illumination_lab(bgr_img, sigma=35.0)
    lab = cv2.cvtColor(norm_bgr, cv2.COLOR_BGR2LAB)
    hsv = cv2.cvtColor(norm_bgr, cv2.COLOR_BGR2HSV)
    b, g, r = cv2.split(norm_bgr.astype(np.float32))

    # ExGR = ExG - ExR = (2G - R - B) - (1.4R - G) = 3G - 2.4R - B, plus ExG = 2G - R - B
    exgr = 3.0 * g - 2.4 * r - b
    exg = 2.0 * g - r - b
    exg_u8 = np.clip((exg - exg.min()) / (exg.max() - exg.min() + 1e-6) * 255.0, 0, 255).astype(np.uint8)
    _, otsu_exg = cv2.threshold(exg_u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    exgr_mask = (exgr > 6.0).astype(np.uint8) * 255

    # LAB a* channel: lower a* = green, higher a* = red/brown soil
    a_ch = lab[:, :, 1]
    _, a_inv_otsu = cv2.threshold(a_ch, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Chromatic green-yellow leaf cue in normalized HSV
    hsv_leaf = cv2.inRange(hsv, np.array([16, 22, 25], dtype=np.uint8), np.array([95, 255, 255], dtype=np.uint8))

    # Fuse ExGR, ExG-Otsu, and LAB a* green-opponent cues while rejecting warm soil (high a*)
    veg_core = cv2.bitwise_or(
        exgr_mask,
        cv2.bitwise_and(cv2.bitwise_or(otsu_exg, hsv_leaf), a_inv_otsu)
    )
    veg_core = cv2.bitwise_and(veg_core, (exg > 2.0).astype(np.uint8) * 255)

    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    clean = cv2.morphologyEx(veg_core, cv2.MORPH_OPEN, k_open, iterations=2)
    clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, k_close, iterations=3)

    # Fill internal necrotic voids via external contour fill
    ext_cnts, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros((h, w), dtype=np.uint8)
    for cnt in ext_cnts:
        if cv2.contourArea(cnt) >= total_pixels * min_leaf_area_ratio * 0.5:
            cv2.drawContours(filled, [cnt], -1, 255, thickness=cv2.FILLED)

    # Marker-controlled watershed to refine overlapping leaf boundaries
    if cv2.countNonZero(filled) > 0:
        sure_bg = cv2.dilate(filled, k_open, iterations=2)
        dist = cv2.distanceTransform(filled, cv2.DIST_L2, 5)
        max_dist = float(dist.max())
        if max_dist > 0:
            _, sure_fg = cv2.threshold(dist, 0.15 * max_dist, 255, 0)
            sure_fg = sure_fg.astype(np.uint8)
            unknown = cv2.subtract(sure_bg, sure_fg)
            num_labels, markers = cv2.connectedComponents(sure_fg)
            markers = markers + 1
            markers[unknown == 255] = 0
            markers_ws = cv2.watershed(norm_bgr.copy(), markers)
            ws_mask = np.where(markers_ws > 1, 255, 0).astype(np.uint8)
            final_cand = cv2.bitwise_and(filled, cv2.dilate(ws_mask, np.ones((5, 5), np.uint8), iterations=1))
        else:
            final_cand = filled
    else:
        final_cand = filled

    contours, _ = cv2.findContours(final_cand, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    leaf_mask = np.zeros((h, w), dtype=np.uint8)
    kept = []
    if contours:
        sorted_c = sorted(contours, key=cv2.contourArea, reverse=True)
        largest = cv2.contourArea(sorted_c[0])
        min_a = max(largest * 0.15, total_pixels * min_leaf_area_ratio)
        for cnt in sorted_c:
            if cv2.contourArea(cnt) >= min_a:
                kept.append(cnt)
                cv2.drawContours(leaf_mask, [cnt], -1, 255, thickness=cv2.FILLED)

    leaf_isolated = cv2.bitwise_and(bgr_img, bgr_img, mask=leaf_mask)
    return leaf_mask, leaf_isolated, kept, norm_bgr


def detect_infected_cep_robust(norm_bgr: np.ndarray, leaf_mask: np.ndarray, min_spot_area: int = 15):
    """
    Alternative B (Selected CEP Method) Lesion Detection:
    Operates on illumination-normalized LAB & HSV representations:
    - LAB a* > 129 detects red/brown necrosis independent of shadow luminance.
    - LAB b* > 142 with HSV H in [14, 34] detects yellow chlorosis.
    - Neutral shadow pixels (low chroma: max(R,G,B) - min(R,G,B) < 18 and S < 45) are suppressed.
    """
    if leaf_mask is None or cv2.countNonZero(leaf_mask) == 0:
        h, w = norm_bgr.shape[:2]
        empty = np.zeros((h, w), dtype=np.uint8)
        return {'cleaned_mask': empty, 'healthy_mask': empty, 'bounding_boxes': [], 'num_patches': 0, 'highlighted_img': norm_bgr.copy()}

    lab = cv2.cvtColor(norm_bgr, cv2.COLOR_BGR2LAB)
    hsv = cv2.cvtColor(norm_bgr, cv2.COLOR_BGR2HSV)
    a_ch = lab[:, :, 1]
    b_ch = lab[:, :, 2]

    # Chromaticity magnitude (suppresses achromatic cast shadows where R ≈ G ≈ B)
    rgb_max = np.max(norm_bgr, axis=2).astype(np.int16)
    rgb_min = np.min(norm_bgr, axis=2).astype(np.int16)
    chroma_mask = ((rgb_max - rgb_min) >= 18).astype(np.uint8) * 255

    # 1. Necrotic / Brown / Rust lesions (LAB a* shift toward red/brown + non-green hue)
    necrosis_lab = (a_ch >= 127).astype(np.uint8) * 255
    brown_hsv = cv2.inRange(hsv, np.array([0, 40, 20], dtype=np.uint8), np.array([25, 255, 210], dtype=np.uint8))
    necrosis_mask = cv2.bitwise_or(cv2.bitwise_and(necrosis_lab, chroma_mask), brown_hsv)

    # 2. Yellow chlorosis (LAB b* high yellow + HSV yellow halo)
    chlorosis_hsv = cv2.inRange(hsv, np.array([16, 48, 65], dtype=np.uint8), np.array([34, 255, 255], dtype=np.uint8))
    chlorosis_lab = ((b_ch >= 145) & (a_ch >= 116)).astype(np.uint8) * 255
    chlorosis_mask = cv2.bitwise_and(cv2.bitwise_or(chlorosis_hsv, chlorosis_lab), chroma_mask)

    raw_inf = cv2.bitwise_or(necrosis_mask, chlorosis_mask)
    raw_inf = cv2.bitwise_and(raw_inf, leaf_mask)

    # Subtract clearly healthy green tissue (Hue 35-92 and green a* < 120)
    healthy_green = cv2.inRange(hsv, np.array([35, 35, 30], dtype=np.uint8), np.array([92, 255, 255], dtype=np.uint8))
    healthy_lab = (a_ch <= 118).astype(np.uint8) * 255
    healthy_strict = cv2.bitwise_and(healthy_green, healthy_lab)
    raw_inf = cv2.bitwise_and(raw_inf, cv2.bitwise_not(healthy_strict))

    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(raw_inf, cv2.MORPH_OPEN, k_open, iterations=1)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, k_close, iterations=2)
    cleaned = cv2.bitwise_and(cleaned, leaf_mask)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filtered = np.zeros_like(cleaned)
    bboxes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_spot_area:
            x, y, bw, bh = cv2.boundingRect(cnt)
            bboxes.append((x, y, bw, bh, int(area)))
            cv2.drawContours(filtered, [cnt], -1, 255, thickness=cv2.FILLED)

    healthy_mask = cv2.bitwise_and(leaf_mask, cv2.bitwise_not(filtered))

    highlighted = norm_bgr.copy()
    overlay = highlighted.copy()
    overlay[filtered == 255] = [20, 20, 230]
    cv2.addWeighted(overlay, 0.6, highlighted, 0.4, 0, highlighted)
    for i, (bx, by, bw, bh, _) in enumerate(bboxes):
        cv2.rectangle(highlighted, (bx, by), (bx + bw, by + bh), (0, 180, 255), 2)
    leaf_cnts, _ = cv2.findContours(leaf_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(highlighted, leaf_cnts, -1, (46, 125, 50), 2)

    return {
        'cleaned_mask': filtered,
        'healthy_mask': healthy_mask,
        'bounding_boxes': bboxes,
        'num_patches': len(bboxes),
        'highlighted_img': highlighted
    }
