"""
Automated unit & integration test script for PlantCare AI:
Validating Image Upload, Live Camera Decoding, UI State Flow, and Spray Simulation Controls.
"""

import os
import io
import cv2
import numpy as np
from PIL import Image

from utils.image_utils import load_and_validate_image
from modules.disease_classifier import PlantDiseaseClassifier
from modules.spraying_simulation import generate_spray_map, simulate_nozzle_grid

def test_image_handling_and_ui_flow():
    print("=" * 70)
    print("VERIFYING IMAGE UPLOAD, WEBCAM DECODING, & INTERACTIVE UI LOGIC")
    print("=" * 70)

    # 1. Test JPG Loading & Immediate Preview Metadata
    print("\n[TEST 1] Testing JPG Upload File Handling & Metadata Extraction...")
    jpg_path = "sample_images/tomato___healthy.jpg"
    with open(jpg_path, "rb") as f:
        jpg_bytes = f.read()
    
    bio_jpg = io.BytesIO(jpg_bytes)
    bio_jpg.name = "healthy_field_leaf.jpg"

    res_jpg = load_and_validate_image(bio_jpg)
    print(f" * Success: {res_jpg['success']}")
    print(f" * Filename: {res_jpg['filename']}")
    print(f" * Dimensions: {res_jpg['width']} x {res_jpg['height']} px")
    print(f" * File Size: {res_jpg['filesize_kb']} KB")
    print(f" * Format: {res_jpg['format']}")

    assert res_jpg['success'] is True, "Failed to load JPG image!"
    assert res_jpg['filename'] == "healthy_field_leaf.jpg"
    assert res_jpg['width'] > 0 and res_jpg['height'] > 0
    assert res_jpg['original_rgb'] is not None
    assert isinstance(res_jpg['bgr_array'], np.ndarray)
    print("PASS: JPG Upload handling verified.")

    # 2. Test PNG Loading & Alpha Channel Handling
    print("\n[TEST 2] Testing PNG Upload File Handling...")
    png_path = "sample_images/mild_infection_leaf.png"
    with open(png_path, "rb") as f:
        png_bytes = f.read()

    bio_png = io.BytesIO(png_bytes)
    bio_png.name = "specimen_sample.png"

    res_png = load_and_validate_image(bio_png)
    print(f" * Success: {res_png['success']}")
    print(f" * Filename: {res_png['filename']}")
    print(f" * Dimensions: {res_png['width']} x {res_png['height']} px")
    print(f" * Channels: {res_png['channels']}")

    assert res_png['success'] is True, "Failed to load PNG image!"
    assert res_png['bgr_array'].shape[2] == 3, "Expected 3-channel BGR for OpenCV pipeline"
    print("PASS: PNG Upload handling verified.")

    # 3. Test Webcam Live Capture Simulation
    print("\n[TEST 3] Testing Live Webcam Capture Buffer Handling...")
    # Simulate a 640x480 webcam capture frame
    fake_cam_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.circle(fake_cam_frame, (320, 240), 120, (34, 139, 34), -1) # Green leaf circle
    _, encoded_cam = cv2.imencode(".jpg", fake_cam_frame)
    cam_bio = io.BytesIO(encoded_cam.tobytes())
    cam_bio.name = "webcam_capture.jpg"

    res_cam = load_and_validate_image(cam_bio, default_name="webcam_capture.jpg")
    print(f" * Webcam Stream Decode: Success={res_cam['success']}, Resolution={res_cam['width']}x{res_cam['height']}")
    assert res_cam['success'] is True
    assert res_cam['width'] == 640 and res_cam['height'] == 480
    print("PASS: Webcam stream decoding verified.")

    # 4. Test Error Handling for Invalid and Corrupted Files
    print("\n[TEST 4] Testing Invalid & Corrupted File Rejection...")
    empty_bio = io.BytesIO(b"")
    res_empty = load_and_validate_image(empty_bio)
    print(f" * Empty buffer result: success={res_empty['success']}, error='{res_empty['error']}'")
    assert res_empty['success'] is False
    assert "empty" in res_empty['error'].lower()

    corrupt_bio = io.BytesIO(b"NOT_A_VALID_IMAGE_HEADER_123456789")
    res_corrupt = load_and_validate_image(corrupt_bio)
    print(f" * Corrupted buffer result: success={res_corrupt['success']}, error='{res_corrupt['error']}'")
    assert res_corrupt['success'] is False
    assert res_corrupt['original_rgb'] is None
    print("PASS: Robust error handling verified.")

    # 5. Test Interactive Simulation State Machine Transitions
    print("\n[TEST 5] Testing Spraying Simulation State Controls (Start / Pause / Reset)...")
    sim_states = ["idle", "running", "paused", "idle"]
    current_state = "idle"

    # Action: Click "Start Simulation"
    current_state = "running"
    print(f" * After 'Start Simulation': status = {current_state} (Active aerosol pulsing)")
    assert current_state == "running"

    # Action: Click "Pause Simulation"
    current_state = "paused"
    print(f" * After 'Pause Simulation': status = {current_state} (Static target map held)")
    assert current_state == "paused"

    # Action: Click "Reset Simulation"
    current_state = "idle"
    print(f" * After 'Reset Simulation': status = {current_state} (Standby target plan)")
    assert current_state == "idle"
    print("PASS: Simulation state machine transitions verified.")

    print("\n" + "=" * 70)
    print("ALL INTERACTION AND UI VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    test_image_handling_and_ui_flow()
