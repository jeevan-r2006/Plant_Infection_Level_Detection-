"""
Asset and Sample Image Generator for Plant Infection Detection Project.
Generates:
1. assets/logo.png: Professional agriculture tech logo.
2. sample_images/healthy_leaf.png: Healthy green leaf (0% infection).
3. sample_images/mild_infection_leaf.png: Leaf with 2-3 small spots (approx 4-6% infection).
4. sample_images/moderate_infection_leaf.png: Leaf with multiple chlorosis/necrosis spots (approx 15-20% infection).
5. sample_images/severe_infection_leaf.png: Severely diseased leaf with extensive blight (approx 40-50% infection).
"""

import os
import cv2
import numpy as np

def create_base_leaf(width=500, height=500):
    """Creates a base healthy leaf image and binary leaf mask on a light neutral background."""
    # Light neutral background (RGB: 245, 245, 245)
    img = np.full((height, width, 3), 245, dtype=np.uint8)
    mask = np.zeros((height, width), dtype=np.uint8)

    # Parametric leaf contour (ovate/cordate shape)
    center_x, center_y = width // 2, int(height * 0.52)
    t = np.linspace(0, 2 * np.pi, 360)
    
    # Parametric equations for natural leaf outline
    r = 180 * (1 - np.sin(t)) * (1 + 0.3 * np.cos(3 * t)) * (0.8 + 0.2 * np.sin(t))
    pts_x = center_x + (r * np.cos(t) * 0.65).astype(np.int32)
    pts_y = center_y - (r * np.sin(t) * 0.85).astype(np.int32)
    
    pts = np.vstack((pts_x, pts_y)).T
    pts = pts.reshape((-1, 1, 2))
    
    # Draw leaf mask
    cv2.fillPoly(mask, [pts], 255)
    
    # Fill leaf with natural green gradient
    for y in range(height):
        for x in range(width):
            if mask[y, x] == 255:
                # Radial and vertical variation for realistic green foliage
                dist_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                factor = np.clip(1.0 - (dist_center / 220.0) * 0.35, 0.65, 1.0)
                
                # Base green RGB: (38, 145, 45) -> BGR: (45, 145, 38)
                base_b = int(35 * factor + (y % 4) * 2)
                base_g = int(145 * factor + ((x + y) % 5) * 3)
                base_r = int(45 * factor + (x % 3) * 2)
                img[y, x] = [np.clip(base_b, 10, 80), np.clip(base_g, 90, 200), np.clip(base_r, 20, 70)]

    # Draw natural leaf venation (Midrib & Lateral secondary veins)
    midrib_start = (center_x, center_y + 140)
    midrib_end = (center_x, center_y - 150)
    cv2.line(img, midrib_start, midrib_end, (70, 180, 80), 3, lineType=cv2.LINE_AA)
    
    # Lateral secondary veins branching off midrib
    for i in range(-110, 110, 25):
        vy = center_y + i
        # Left lateral vein
        cv2.line(img, (center_x, vy), (center_x - 70, vy - 35), (65, 175, 75), 2, lineType=cv2.LINE_AA)
        # Right lateral vein
        cv2.line(img, (center_x, vy), (center_x + 70, vy - 35), (65, 175, 75), 2, lineType=cv2.LINE_AA)

    # Smooth leaf interior slightly while keeping edge crisp
    leaf_only = cv2.bitwise_and(img, img, mask=mask)
    bg_only = cv2.bitwise_and(img, img, mask=cv2.bitwise_not(mask))
    leaf_blurred = cv2.GaussianBlur(leaf_only, (3, 3), 0)
    img = np.where(mask[:, :, np.newaxis] == 255, leaf_blurred, bg_only)

    return img, mask, center_x, center_y

def add_infection_spots(base_img, mask, spots):
    """
    Adds realistic fungal/bacterial infection lesions onto the leaf.
    spots: list of tuples (cx, cy, outer_radius, inner_radius)
    Outer halo is chlorotic yellow; inner core is necrotic brown/black.
    """
    img = base_img.copy()
    
    for (cx, cy, r_outer, r_inner) in spots:
        # Create circular/elliptical chlorotic (yellow) halo
        y_indices, x_indices = np.ogrid[:img.shape[0], :img.shape[1]]
        dist = np.sqrt((x_indices - cx)**2 + (y_indices - cy)**2)
        
        # Yellow chlorosis halo: BGR ~(30, 200, 215)
        halo_condition = (dist <= r_outer) & (mask == 255)
        for c, val in enumerate([30, 195, 215]): # B, G, R
            img[:, :, c] = np.where(halo_condition, (img[:, :, c] * 0.25 + val * 0.75).astype(np.uint8), img[:, :, c])
            
        # Brown necrotic core: BGR ~(20, 60, 135)
        core_condition = (dist <= r_inner) & (mask == 255)
        for c, val in enumerate([22, 62, 138]): # Dark brown necrotic core
            # Add subtle spot texture variation
            noise = np.random.randint(-10, 10, size=img.shape[:2])
            target_val = np.clip(val + noise, 10, 255).astype(np.uint8)
            img[:, :, c] = np.where(core_condition, target_val, img[:, :, c])

        # Dark necrotic center specks
        speck_condition = (dist <= max(2, r_inner // 2)) & (mask == 255)
        for c, val in enumerate([15, 35, 75]): # Deep charred necrosis
            img[:, :, c] = np.where(speck_condition, val, img[:, :, c])

    return img

def generate_logo(path="assets/logo.png"):
    """Generates a high-resolution professional project logo."""
    size = 400
    logo = np.zeros((size, size, 4), dtype=np.uint8) # Transparent RGBA
    
    # Outer circular badge with clean agricultural emerald green gradient
    cx, cy = size // 2, size // 2
    cv2.circle(logo, (cx, cy), 185, (46, 125, 50, 255), -1, lineType=cv2.LINE_AA)
    cv2.circle(logo, (cx, cy), 170, (232, 245, 233, 255), -1, lineType=cv2.LINE_AA)
    cv2.circle(logo, (cx, cy), 160, (255, 255, 255, 255), -1, lineType=cv2.LINE_AA)

    # Stylized central leaf
    t = np.linspace(0, 2 * np.pi, 200)
    r = 110 * (1 - np.sin(t)) * (1 + 0.2 * np.cos(3 * t))
    pts_x = cx + (r * np.cos(t) * 0.55).astype(np.int32)
    pts_y = cy + 20 - (r * np.sin(t) * 0.7).astype(np.int32)
    pts = np.vstack((pts_x, pts_y)).T.reshape((-1, 1, 2))
    cv2.fillPoly(logo, [pts], (46, 125, 50, 255))
    
    # Crosshair / Precision spray target nozzle circle
    cv2.circle(logo, (cx + 25, cy - 20), 40, (220, 50, 40, 255), 4, lineType=cv2.LINE_AA)
    cv2.circle(logo, (cx + 25, cy - 20), 18, (220, 50, 40, 255), 3, lineType=cv2.LINE_AA)
    cv2.circle(logo, (cx + 25, cy - 20), 5, (220, 50, 40, 255), -1, lineType=cv2.LINE_AA)
    
    # Spray droplets
    droplet_coords = [(cx + 25, cy - 75), (cx + 5, cy - 85), (cx + 45, cy - 85), (cx + 25, cy + 35)]
    for dx, dy in droplet_coords:
        cv2.circle(logo, (dx, dy), 5, (0, 160, 240, 255), -1, lineType=cv2.LINE_AA)
        
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, logo)
    print(f"[✓] Created logo: {path}")

def generate_all_samples():
    """Generates healthy, mild, moderate, and severe sample leaf images."""
    os.makedirs("sample_images", exist_ok=True)
    base_img, mask, cx, cy = create_base_leaf()

    # 1. Healthy Leaf
    healthy_path = "sample_images/healthy_leaf.png"
    cv2.imwrite(healthy_path, base_img)
    print(f"[✓] Created {healthy_path}")

    # 2. Mild Infection (approx 3-6% of leaf area)
    # 3 small spots
    mild_spots = [
        (cx - 35, cy - 40, 16, 9),
        (cx + 40, cy + 20, 18, 10),
        (cx - 20, cy + 60, 14, 7),
    ]
    mild_img = add_infection_spots(base_img, mask, mild_spots)
    mild_path = "sample_images/mild_infection_leaf.png"
    cv2.imwrite(mild_path, mild_img)
    print(f"[✓] Created {mild_path}")

    # 3. Moderate Infection (approx 15-22% of leaf area)
    # 8 medium spots
    mod_spots = [
        (cx - 45, cy - 60, 26, 16),
        (cx + 35, cy - 50, 24, 14),
        (cx - 30, cy + 10, 28, 18),
        (cx + 45, cy + 25, 25, 15),
        (cx - 15, cy + 70, 22, 12),
        (cx + 25, cy + 85, 20, 11),
        (cx, cy - 10, 24, 14),
        (cx - 60, cy - 15, 22, 12),
    ]
    mod_img = add_infection_spots(base_img, mask, mod_spots)
    mod_path = "sample_images/moderate_infection_leaf.png"
    cv2.imwrite(mod_path, mod_img)
    print(f"[✓] Created {mod_path}")

    # 4. Severe Infection (>30% of leaf area)
    # 14 large overlapping lesions with extensive necrosis and chlorosis
    sev_spots = [
        (cx - 50, cy - 80, 38, 26),
        (cx + 40, cy - 70, 42, 28),
        (cx - 60, cy - 30, 45, 30),
        (cx + 50, cy - 20, 40, 26),
        (cx - 35, cy + 20, 44, 30),
        (cx + 35, cy + 30, 42, 28),
        (cx - 40, cy + 70, 36, 24),
        (cx + 20, cy + 80, 38, 25),
        (cx, cy - 30, 45, 32),
        (cx, cy + 40, 40, 26),
        (cx - 20, cy - 110, 32, 20),
        (cx + 15, cy - 115, 34, 22),
    ]
    sev_img = add_infection_spots(base_img, mask, sev_spots)
    sev_path = "sample_images/severe_infection_leaf.png"
    cv2.imwrite(sev_path, sev_img)
    print(f"[✓] Created {sev_path}")

if __name__ == "__main__":
    generate_logo()
    generate_all_samples()
