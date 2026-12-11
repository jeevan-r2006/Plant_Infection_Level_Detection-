"""
Module 7: Intelligent Pesticide Spraying Simulation
Provides visual simulation of targeted pesticide application using the infected-region mask:
- Highlights infected areas in red and healthy areas in green.
- Shows target spray nozzles / crosshairs on infected patches.
- Simulates an M x N micro-nozzle agricultural boom grid (Nozzle ON vs Nozzle OFF).
- Calculates precision pesticide savings compared to indiscriminate blanket full-leaf spraying.
- Generates animated spray mist / droplet frames.
"""

import cv2
import numpy as np
import random

def generate_spray_map(
    original_bgr: np.ndarray,
    leaf_mask: np.ndarray,
    infection_mask: np.ndarray,
    bounding_boxes: list = None,
    spray_radius_buffer: int = 15
) -> dict:
    """
    Creates a high-contrast targeted pesticide spraying plan.
    Healthy regions are shaded in green, infected regions in red,
    and targeted nozzle spray centers are highlighted with crosshairs and spray cones.
    
    Parameters:
        original_bgr: Preprocessed original BGR image.
        leaf_mask: Binary mask of the leaf.
        infection_mask: Binary mask of detected disease patches.
        bounding_boxes: List of (x, y, w, h, area) for detected patches.
        spray_radius_buffer: Extra pixel margin around infection to ensure complete coverage.
        
    Returns:
        dict containing:
            - 'spray_overlay_bgr': Image with green healthy, red infected, and spray targets
            - 'spray_mask': Binary mask of active pesticide deposition area
            - 'nozzle_targets': List of (cx, cy, radius) spray points
            - 'savings_percentage': Estimated pesticide saved vs full blanket spray
    """
    h, w = original_bgr.shape[:2]
    overlay = original_bgr.copy()
    
    # 1. Color healthy leaf tissue in pleasant Green (BGR: 46, 125, 50)
    healthy_mask = cv2.bitwise_and(leaf_mask, cv2.bitwise_not(infection_mask))
    green_layer = np.zeros_like(original_bgr)
    green_layer[healthy_mask == 255] = [50, 160, 60] # Green in BGR
    
    # 2. Color infected leaf tissue in vivid Red (BGR: 20, 20, 220)
    red_layer = np.zeros_like(original_bgr)
    red_layer[infection_mask == 255] = [20, 20, 220] # Red in BGR
    
    # Blend tinted tissue with base image
    combined_tint = cv2.add(green_layer, red_layer)
    cv2.addWeighted(combined_tint, 0.45, overlay, 0.55, 0, overlay)

    # 3. Calculate targeted nozzle spray coordinates
    nozzle_targets = []
    spray_mask = np.zeros((h, w), dtype=np.uint8)

    if bounding_boxes:
        for i, (bx, by, bw, bh, b_area) in enumerate(bounding_boxes):
            cx = bx + bw // 2
            cy = by + bh // 2
            r = int(max(bw, bh) // 2 + spray_radius_buffer)
            nozzle_targets.append((cx, cy, r))
            cv2.circle(spray_mask, (cx, cy), r, 255, -1)
    elif cv2.countNonZero(infection_mask) > 0:
        # Fallback to moments of connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(infection_mask)
        for i in range(1, num_labels):
            cx, cy = int(centroids[i][0]), int(centroids[i][1])
            area = stats[i, cv2.CC_STAT_AREA]
            r = int(np.sqrt(area / np.pi) + spray_radius_buffer)
            nozzle_targets.append((cx, cy, r))
            cv2.circle(spray_mask, (cx, cy), r, 255, -1)

    # Ensure spray mask is bounded to leaf area (no spraying empty air/background)
    spray_mask = cv2.bitwise_and(spray_mask, leaf_mask)

    # 4. Draw spray crosshairs and nozzle coverage rings on overlay
    for idx, (cx, cy, r) in enumerate(nozzle_targets):
        # Outer spray dispersion ring (Cyan / High-visibility blue: BGR: 255, 200, 0)
        cv2.circle(overlay, (cx, cy), r, (255, 200, 0), 2, lineType=cv2.LINE_AA)
        # Inner target circle
        cv2.circle(overlay, (cx, cy), 6, (0, 255, 255), -1, lineType=cv2.LINE_AA)
        # Nozzle Crosshair lines
        ch_len = 12
        cv2.line(overlay, (cx - ch_len, cy), (cx + ch_len, cy), (0, 255, 255), 2, lineType=cv2.LINE_AA)
        cv2.line(overlay, (cx, cy - ch_len), (cx, cy + ch_len), (0, 255, 255), 2, lineType=cv2.LINE_AA)
        # Nozzle ID tag
        tag = f"NZ-{idx+1} [SPRAY ON]"
        cv2.putText(overlay, tag, (cx + 10, cy - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)

    # 5. Calculate chemical savings vs full-leaf blanket spray
    total_leaf_px = max(1, cv2.countNonZero(leaf_mask))
    sprayed_px = cv2.countNonZero(spray_mask)
    # If healthy, 100% saved; else savings = (leaf_area - sprayed_area) / leaf_area * 100
    if len(nozzle_targets) == 0:
        savings_pct = 100.0
    else:
        # Savings is the healthy leaf percentage that does NOT receive pesticide
        savings_pct = max(0.0, round((1.0 - (sprayed_px / total_leaf_px)) * 100.0, 2))

    return {
        'spray_overlay_bgr': overlay,
        'spray_mask': spray_mask,
        'nozzle_targets': nozzle_targets,
        'savings_percentage': savings_pct
    }

def simulate_nozzle_grid(
    leaf_mask: np.ndarray,
    infection_mask: np.ndarray,
    grid_rows: int = 8,
    grid_cols: int = 8
) -> dict:
    """
    Simulates an intelligent agricultural automated boom sprayer with an M x N nozzle matrix.
    Each cell in the grid represents an individual micro-solenoid valve nozzle.
    A nozzle fires (ON) ONLY if disease symptoms are detected in its sector.
    
    Returns:
        dict containing:
            - 'grid_status': 2D numpy array (1=Active/Spray ON, 0=Inactive/OFF, -1=Outside Leaf)
            - 'active_nozzles': Count of active firing nozzles
            - 'inactive_leaf_nozzles': Count of leaf nozzles kept OFF to prevent chemical waste
            - 'total_grid_cells': Total grid cells
            - 'efficiency_score': Percentage of chemical saved compared to blanket spray
    """
    h, w = leaf_mask.shape[:2]
    cell_h = h // grid_rows
    cell_w = w // grid_cols

    grid_status = np.zeros((grid_rows, grid_cols), dtype=int)
    active_count = 0
    leaf_cells = 0

    for r in range(grid_rows):
        for c in range(grid_cols):
            y1, y2 = r * cell_h, (r + 1) * cell_h if r < grid_rows - 1 else h
            x1, x2 = c * cell_w, (c + 1) * cell_w if c < grid_cols - 1 else w

            cell_leaf = leaf_mask[y1:y2, x1:x2]
            cell_inf = infection_mask[y1:y2, x1:x2]

            leaf_pixels = cv2.countNonZero(cell_leaf)
            inf_pixels = cv2.countNonZero(cell_inf)

            if leaf_pixels > (cell_h * cell_w * 0.05):
                leaf_cells += 1
                if inf_pixels > (cell_h * cell_w * 0.01) or inf_pixels >= 10:
                    grid_status[r, c] = 1 # Active / Firing
                    active_count += 1
                else:
                    grid_status[r, c] = 0 # Idle / Leaf Healthy
            else:
                grid_status[r, c] = -1 # Background / No leaf

    inactive_leaf_cells = max(0, leaf_cells - active_count)
    efficiency = round((inactive_leaf_cells / leaf_cells * 100.0), 1) if leaf_cells > 0 else 100.0

    return {
        'grid_status': grid_status,
        'active_nozzles': active_count,
        'inactive_leaf_nozzles': inactive_leaf_cells,
        'total_leaf_cells': leaf_cells,
        'total_grid_cells': grid_rows * grid_cols,
        'chemical_saved_pct': efficiency
    }

def generate_spray_animation_frames(
    base_bgr: np.ndarray,
    nozzle_targets: list,
    num_frames: int = 8
) -> list[np.ndarray]:
    """
    Generates a sequence of visual simulation frames showing pulsating pesticide spray droplets
    and mist radiating from active nozzles directly onto the infected regions.
    
    Returns:
        List of BGR frames for animation or video export.
    """
    frames = []
    h, w = base_bgr.shape[:2]

    # Deterministic seed for reproducible aesthetic droplet patterns
    np.random.seed(42)

    for f in range(num_frames):
        frame = base_bgr.copy()
        pulse = (f / num_frames)

        for cx, cy, r in nozzle_targets:
            # Active pulsing dispersion wave
            current_r = int(r * (0.6 + 0.4 * pulse))
            alpha_wave = max(0.1, 1.0 - pulse)
            
            # Draw semi-transparent mist cone
            mist_overlay = frame.copy()
            cv2.circle(mist_overlay, (cx, cy), current_r, (255, 230, 100), -1)
            cv2.addWeighted(mist_overlay, 0.25 * alpha_wave, frame, 1.0 - (0.25 * alpha_wave), 0, frame)
            
            # Outer ring
            cv2.circle(frame, (cx, cy), current_r, (255, 220, 0), 2, lineType=cv2.LINE_AA)

            # Draw micro-spray droplet particles
            num_droplets = 24
            for d in range(num_droplets):
                angle = (d / num_droplets) * 2 * np.pi + (f * 0.2)
                dist = (0.2 + 0.8 * ((d * 7 + f * 5) % 11) / 10.0) * current_r
                dx = int(cx + dist * np.cos(angle))
                dy = int(cy + dist * np.sin(angle))
                
                if 0 <= dx < w and 0 <= dy < h:
                    cv2.circle(frame, (dx, dy), 2, (255, 255, 255), -1) # White aerosol droplet
                    cv2.circle(frame, (dx, dy), 1, (240, 200, 50), -1) # Sky blue / pesticide tint

            # Central nozzle head
            cv2.circle(frame, (cx, cy), 5, (0, 255, 255), -1)
            cv2.putText(frame, "SPRAY ACTIVE", (cx - 36, cy + r + 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1, cv2.LINE_AA)

        frames.append(frame)

    return frames
