"""
Dataset Preparation Script for Plant Infection Detection Deep Learning Pipeline.
Downloads genuine, publicly available tomato leaf images from the official
PlantVillage repository on GitHub across all 10 tomato classes:
1. Tomato___healthy
2. Tomato___Early_blight
3. Tomato___Late_blight
4. Tomato___Bacterial_spot
5. Tomato___Leaf_Mold
6. Tomato___Septoria_leaf_spot
7. Tomato___Spider_mites_Two_spotted_spider_mite
8. Tomato___Target_Spot
9. Tomato___Tomato_mosaic_virus
10. Tomato___Tomato_Yellow_Leaf_Curl_Virus

Splits the dataset into stratified train, val, and independent test directories.
"""

import os
import json
import random
import urllib.request
import urllib.parse
from PIL import Image

REPO_API_BASE = "https://api.github.com/repos/spMohanty/PlantVillage-Dataset/contents/raw/color"

# Mapping from GitHub folder name to standardized local class name
CLASS_MAPPING = {
    "Tomato___healthy": "Tomato___healthy",
    "Tomato___Early_blight": "Tomato___Early_blight",
    "Tomato___Late_blight": "Tomato___Late_blight",
    "Tomato___Bacterial_spot": "Tomato___Bacterial_spot",
    "Tomato___Leaf_Mold": "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot": "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite": "Tomato___Spider_mites_Two_spotted_spider_mite",
    "Tomato___Target_Spot": "Tomato___Target_Spot",
    "Tomato___Tomato_mosaic_virus": "Tomato___Tomato_mosaic_virus",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "Tomato___Tomato_Yellow_Leaf_Curl_Virus"
}

SAMPLES_PER_CLASS = 24  # 16 train, 4 val, 4 test per class = 240 images total

def prepare_data():
    base_dir = "dataset"
    train_dir = os.path.join(base_dir, "train")
    val_dir = os.path.join(base_dir, "val")
    test_dir = os.path.join(base_dir, "test")
    sample_dir = "sample_images"

    for d in [train_dir, val_dir, test_dir, sample_dir]:
        os.makedirs(d, exist_ok=True)

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    random.seed(42)

    total_downloaded = 0

    for remote_folder, local_class in CLASS_MAPPING.items():
        print(f"\n[+] Processing class: {local_class} (remote: '{remote_folder}')")
        
        # Create class folders in train, val, test
        os.makedirs(os.path.join(train_dir, local_class), exist_ok=True)
        os.makedirs(os.path.join(val_dir, local_class), exist_ok=True)
        os.makedirs(os.path.join(test_dir, local_class), exist_ok=True)

        api_url = f"{REPO_API_BASE}/{urllib.parse.quote(remote_folder)}"
        try:
            req = urllib.request.Request(api_url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                remote_files = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"    [!] Failed to fetch file list for {remote_folder}: {e}")
            continue

        # Filter image files
        img_items = [item for item in remote_files if item["name"].lower().endswith((".jpg", ".jpeg", ".png"))]
        print(f"    Found {len(img_items)} remote images.")

        # Take first SAMPLES_PER_CLASS images deterministically
        selected_items = img_items[:SAMPLES_PER_CLASS]
        random.shuffle(selected_items)

        # Split 16 train (66.7%), 4 val (16.7%), 4 test (16.7%)
        train_items = selected_items[:16]
        val_items = selected_items[16:20]
        test_items = selected_items[20:24]

        splits = [
            ("train", train_items, os.path.join(train_dir, local_class)),
            ("val", val_items, os.path.join(val_dir, local_class)),
            ("test", test_items, os.path.join(test_dir, local_class)),
        ]

        class_count = 0
        for split_name, items, dest_folder in splits:
            for idx, item in enumerate(items):
                dest_path = os.path.join(dest_folder, f"{local_class}_{idx+1}.jpg")
                try:
                    dl_req = urllib.request.Request(item["download_url"], headers=headers)
                    with urllib.request.urlopen(dl_req, timeout=20) as dl_resp:
                        img_data = dl_resp.read()
                    with open(dest_path, "wb") as f:
                        f.write(img_data)
                    
                    # Validate image
                    with Image.open(dest_path) as im:
                        im.verify()
                    class_count += 1
                except Exception as e:
                    print(f"    [!] Failed {item['name']}: {e}")
                    if os.path.exists(dest_path):
                        os.remove(dest_path)

        # Also copy the first test image into sample_images for demo UI
        first_img_path = os.path.join(train_dir, local_class, f"{local_class}_1.jpg")
        if os.path.exists(first_img_path):
            sample_dest = os.path.join(sample_dir, f"{local_class.lower()}.jpg")
            with open(first_img_path, "rb") as src, open(sample_dest, "wb") as dst:
                dst.write(src.read())

        print(f"    [✓] Saved {class_count} images for {local_class}.")
        total_downloaded += class_count

    print(f"\n[✓] Dataset successfully created with {total_downloaded} verified images.")

if __name__ == "__main__":
    prepare_data()
