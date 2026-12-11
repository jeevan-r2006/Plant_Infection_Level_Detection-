"""
Script to download genuine, publicly available tomato leaf images from the
official PlantVillage dataset repository on GitHub:
https://github.com/spMohanty/PlantVillage-Dataset

Downloads:
- 3 healthy tomato leaves
- 5 infected tomato leaves with distinct infection patterns (Bacterial Spot, Early Blight, Late Blight, Septoria, Yellow Leaf Curl)
"""

import os
import json
import urllib.request
import urllib.parse
import cv2

REPO_API_BASE = "https://api.github.com/repos/spMohanty/PlantVillage-Dataset/contents/raw/color"
RAW_BASE_URL = "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color"

TARGET_CLASSES = {
    "Tomato___healthy": [
        ("tomato_healthy_1.jpg", 0),
        ("tomato_healthy_2.jpg", 1),
        ("tomato_healthy_3.jpg", 2),
    ],
    "Tomato___Bacterial_spot": [
        ("tomato_bacterial_spot.jpg", 0),
    ],
    "Tomato___Early_blight": [
        ("tomato_early_blight.jpg", 0),
    ],
    "Tomato___Late_blight": [
        ("tomato_late_blight.jpg", 0),
    ],
    "Tomato___Septoria_leaf_spot": [
        ("tomato_septoria_leaf_spot.jpg", 0),
    ],
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": [
        ("tomato_yellow_leaf_curl.jpg", 0),
    ]
}

def download_samples():
    output_dir = "sample_images"
    os.makedirs(output_dir, exist_ok=True)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    downloaded_records = []

    for class_folder, target_list in TARGET_CLASSES.items():
        api_url = f"{REPO_API_BASE}/{urllib.parse.quote(class_folder)}"
        print(f"\n[+] Querying {class_folder}...")
        
        try:
            req = urllib.request.Request(api_url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                file_list = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"[!] Failed to fetch list for {class_folder}: {e}")
            continue

        for dest_filename, file_index in target_list:
            if file_index < len(file_list):
                remote_item = file_list[file_index]
                download_url = remote_item["download_url"]
                dest_path = os.path.join(output_dir, dest_filename)

                print(f"    --> Downloading {remote_item['name']} -> {dest_path}")
                try:
                    dl_req = urllib.request.Request(download_url, headers=headers)
                    with urllib.request.urlopen(dl_req, timeout=20) as dl_resp:
                        img_data = dl_resp.read()
                        with open(dest_path, "wb") as f:
                            f.write(img_data)
                    
                    # Verify with OpenCV
                    img = cv2.imread(dest_path)
                    if img is not None and img.size > 0:
                        h, w, c = img.shape
                        print(f"    [✓] Validated image {dest_filename}: {w}x{h} ({len(img_data)} bytes)")
                        downloaded_records.append((dest_filename, class_folder, f"{w}x{h}"))
                    else:
                        print(f"    [!] Downloaded file invalid or unreadable with cv2: {dest_path}")
                except Exception as e:
                    print(f"    [!] Error downloading {dest_filename}: {e}")

    print(f"\n[✓] Successfully downloaded and validated {len(downloaded_records)} PlantVillage leaf images.")
    return downloaded_records

if __name__ == "__main__":
    download_samples()
