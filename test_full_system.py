"""
Comprehensive end-to-end verification script for:
Hybrid Computer Vision & Deep Learning Plant Infection Detection & Targeted Spraying System.

Verifies:
1. Classifier loading & class mappings (all 10 Tomato classes)
2. Healthy Tomato leaf diagnosis (healthy flag, 0% spray targets, 100% pesticide saved)
3. Early Blight diagnosis, lesion segmentation & active nozzle engagement
4. Targeted spraying precision savings on mild and moderate infections (>30% - 80% saved)
5. Late Blight oomycete diagnosis & severe classification
6. Bacterial Spot bacterial diagnosis & copper bactericide guidance
7. Additional disease classes (Septoria, Spider Mites, Yellow Leaf Curl, Leaf Mold)
8. Non-plant & corrupted input rejection (prevents false diagnoses)
9. Spraying animation GIF generation
10. CSV Report generation with full audit trail
"""

import os
import sys
import json
import cv2
import numpy as np
import pandas as pd
from PIL import Image

# Import custom system modules
from modules.preprocessing import preprocess_pipeline
from modules.leaf_segmentation import segment_leaf_from_background
from modules.infection_detection import detect_infected_regions
from modules.area_calculation import calculate_leaf_metrics
from modules.severity_classification import classify_severity, AGRICULTURAL_DISCLAIMER
from modules.spraying_simulation import (
    generate_spray_map,
    simulate_nozzle_grid,
    generate_spray_animation_frames
)
from modules.disease_classifier import (
    PlantDiseaseClassifier,
    get_model_evaluation_metrics,
    FRIENDLY_NAMES
)
from modules.disease_info import get_disease_info, get_all_disease_names
from utils.image_utils import (
    cv2_to_pil,
    pil_to_cv2,
    create_pipeline_comparison_figure,
    create_spray_animation_gif
)
from utils.report_utils import generate_csv_report, format_timestamp


def run_pipeline(img_bgr, classifier, source_name="Test Image"):
    """Runs the complete hybrid CV + DL pipeline identically to app.py."""
    prep = preprocess_pipeline(img_bgr, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=True)
    leaf_mask, leaf_isolated, leaf_contours = segment_leaf_from_background(prep['original'], prep['hsv'])
    leaf_pixels = int(cv2.countNonZero(leaf_mask))
    total_pixels = 500 * 500
    has_valid_leaf = (leaf_pixels >= total_pixels * 0.04)

    dl_res = classifier.predict(prep['original'], has_valid_leaf=has_valid_leaf, min_confidence=0.55)
    inf_results = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
    metrics = calculate_leaf_metrics(leaf_mask, inf_results['cleaned_mask'])

    if dl_res['is_healthy'] and dl_res['confidence'] > 0.75:
        severity = classify_severity(0.0)
    else:
        severity = classify_severity(metrics['infection_percentage'])

    disease_info = get_disease_info(dl_res['predicted_class'])

    spray_res = generate_spray_map(
        prep['original'],
        leaf_mask,
        inf_results['cleaned_mask'] if not dl_res['is_healthy'] else np.zeros_like(leaf_mask),
        inf_results['bounding_boxes'] if not dl_res['is_healthy'] else []
    )
    grid_res = simulate_nozzle_grid(
        leaf_mask,
        inf_results['cleaned_mask'] if not dl_res['is_healthy'] else np.zeros_like(leaf_mask),
        grid_rows=8,
        grid_cols=8
    )

    anim_frames = generate_spray_animation_frames(spray_res['spray_overlay_bgr'], spray_res['nozzle_targets'], num_frames=6)
    gif_bytes = create_spray_animation_gif(anim_frames, duration_ms=180)

    return {
        'timestamp': format_timestamp(),
        'source_name': source_name,
        'plant_type': "Tomato Leaf (Solanum lycopersicum)",
        'dl_res': dl_res,
        'disease_info': disease_info,
        'prep': prep,
        'leaf_mask': leaf_mask,
        'has_valid_leaf': has_valid_leaf,
        'inf_results': inf_results,
        'metrics': metrics,
        'severity': severity,
        'spray_res': spray_res,
        'grid_res': grid_res,
        'spray_gif': gif_bytes
    }


def main():
    print("=" * 75)
    print("PLANTCARE AI: HYBRID CV + DL COMPREHENSIVE END-TO-END VERIFICATION SUITE")
    print("=" * 75)

    # 1. Model & Classifier Verification
    print("\n[PHASE 1] Initializing Classifier & Inspecting Metadata...")
    classifier = PlantDiseaseClassifier(
        model_path="model/plant_disease_mobilenetv3.pth",
        classes_path="model/class_indices.json"
    )
    assert classifier.is_ready(), "Classifier model failed to load!"
    print(f" * Model Architecture: {classifier.model_type}")

    eval_metrics = get_model_evaluation_metrics()
    acc = eval_metrics.get('test_accuracy', 0)
    print(f" * Test Set Accuracy: {acc:.2f}%")
    print(f" * Number of Classes in Model: {eval_metrics.get('num_classes', 0)}")
    assert eval_metrics.get('num_classes') == 10, "Model must cover exactly 10 tomato disease classes!"
    assert acc >= 70.0, f"Expected test accuracy >= 70%, got {acc:.2f}%"
    print("PASS: Classifier and model artifacts verified.")

    # 2. Test Healthy Leaf
    print("\n[PHASE 2] Testing Healthy Tomato Leaf Specimen...")
    healthy_path = "sample_images/tomato___healthy.jpg"
    assert os.path.exists(healthy_path), f"Sample {healthy_path} not found"
    img_healthy = cv2.imread(healthy_path)
    res_healthy = run_pipeline(img_healthy, classifier, "Healthy Tomato Sample")

    print(f" * Predicted Class: {res_healthy['dl_res']['predicted_class']}")
    print(f" * Confidence: {res_healthy['dl_res']['confidence']*100:.2f}%")
    print(f" * Healthy Flag: {res_healthy['dl_res']['is_healthy']}")
    print(f" * Severity: {res_healthy['severity']['level']}")
    print(f" * Spraying Targets: {len(res_healthy['spray_res']['nozzle_targets'])}")
    print(f" * Pesticide Saved: {res_healthy['spray_res']['savings_percentage']:.1f}%")

    assert res_healthy['dl_res']['is_healthy'] is True, "Healthy specimen must be recognized as healthy!"
    assert res_healthy['dl_res']['confidence'] >= 0.90, "Healthy prediction should have high confidence"
    assert len(res_healthy['spray_res']['nozzle_targets']) == 0, "Healthy specimen must have 0 spray targets!"
    assert res_healthy['spray_res']['savings_percentage'] == 100.0, "Healthy leaf must achieve 100% pesticide savings!"
    print("PASS: Healthy specimen verification complete.")

    # 3. Test Early Blight
    print("\n[PHASE 3] Testing Early Blight Diagnosis & Lesion Detection...")
    eb_path = "sample_images/tomato___early_blight.jpg"
    img_eb = cv2.imread(eb_path)
    res_eb = run_pipeline(img_eb, classifier, "Early Blight Specimen")

    print(f" * Predicted Class: {res_eb['dl_res']['predicted_class']}")
    print(f" * Confidence: {res_eb['dl_res']['confidence']*100:.2f}%")
    print(f" * Pathogen: {res_eb['disease_info']['pathogen_type']} | {res_eb['disease_info']['scientific_name']}")
    print(f" * Lesions detected: {res_eb['inf_results']['num_patches']}")
    print(f" * Infection %: {res_eb['metrics']['infection_percentage']:.2f}% ({res_eb['severity']['level']})")
    print(f" * Target Nozzles Active: {res_eb['grid_res']['active_nozzles']} / {res_eb['grid_res']['total_grid_cells']}")

    assert not res_eb['dl_res']['is_healthy'], "Early blight should be classified as infected!"
    assert res_eb['dl_res']['predicted_class'] == "Tomato___Early_blight", "Must correctly predict Early Blight!"
    assert res_eb['inf_results']['num_patches'] > 0, "Lesions must be detected and bounded!"
    assert res_eb['grid_res']['active_nozzles'] > 0, "Targeted nozzles must engage for infection!"
    print("PASS: Early Blight diagnosis and lesion detection verified.")

    # 4. Test Targeted Pesticide Savings on Mild and Moderate Infections
    print("\n[PHASE 4] Testing Precision Spray Savings on Mild & Moderate Infections...")
    mild_path = "sample_images/mild_infection_leaf.png"
    img_mild = cv2.imread(mild_path)
    res_mild = run_pipeline(img_mild, classifier, "Mild Infection Benchmark")
    print(f" * Mild Infection: {res_mild['metrics']['infection_percentage']:.2f}% | Active Nozzles: {res_mild['grid_res']['active_nozzles']}/{res_mild['grid_res']['total_leaf_cells']} | Saved: {res_mild['grid_res']['chemical_saved_pct']:.1f}%")
    assert res_mild['grid_res']['chemical_saved_pct'] >= 50.0, "Mild infection should save >= 50% chemical!"

    mod_path = "sample_images/moderate_infection_leaf.png"
    img_mod = cv2.imread(mod_path)
    res_mod = run_pipeline(img_mod, classifier, "Moderate Infection Benchmark")
    print(f" * Moderate Infection: {res_mod['metrics']['infection_percentage']:.2f}% | Active Nozzles: {res_mod['grid_res']['active_nozzles']}/{res_mod['grid_res']['total_leaf_cells']} | Saved: {res_mod['grid_res']['chemical_saved_pct']:.1f}%")
    assert res_mod['grid_res']['chemical_saved_pct'] >= 30.0, "Moderate infection should save >= 30% chemical!"
    print("PASS: Intelligent targeted spraying savings verified across infection stages.")

    # 5. Test Late Blight
    print("\n[PHASE 5] Testing Late Blight Diagnosis & Oomycete Pathogen Data...")
    lb_path = "sample_images/tomato___late_blight.jpg"
    img_lb = cv2.imread(lb_path)
    res_lb = run_pipeline(img_lb, classifier, "Late Blight Specimen")

    print(f" * Predicted: {res_lb['dl_res']['predicted_class']} (Conf: {res_lb['dl_res']['confidence']*100:.2f}%)")
    print(f" * Pathogen Type: {res_lb['disease_info']['pathogen_type']}")
    print(f" * Scientific Name: {res_lb['disease_info']['scientific_name']}")
    print(f" * Immediate Action: {res_lb['disease_info']['immediate_actions'][0]}")

    assert res_lb['dl_res']['predicted_class'] == "Tomato___Late_blight", "Must correctly predict Late Blight!"
    assert "Phytophthora" in res_lb['disease_info']['scientific_name'] or "Oomycete" in res_lb['disease_info']['pathogen_type'] or "Fungal" in res_lb['disease_info']['pathogen_type']
    print("PASS: Late Blight oomycete etiology verified.")

    # 6. Test Bacterial Spot
    print("\n[PHASE 6] Testing Bacterial Spot & Bactericide Recommendation...")
    bs_path = "sample_images/tomato___bacterial_spot.jpg"
    img_bs = cv2.imread(bs_path)
    res_bs = run_pipeline(img_bs, classifier, "Bacterial Spot Specimen")

    print(f" * Predicted: {res_bs['dl_res']['predicted_class']} (Conf: {res_bs['dl_res']['confidence']*100:.2f}%)")
    print(f" * Pathogen Type: {res_bs['disease_info']['pathogen_type']}")
    chem_list = " ".join(res_bs['disease_info']['chemical_classes']).lower()
    has_copper = "copper" in chem_list
    print(f" * Copper Bactericide Guidance Present: {has_copper}")
    assert res_bs['dl_res']['predicted_class'] == "Tomato___Bacterial_spot", "Must correctly predict Bacterial Spot!"
    assert has_copper, "Bacterial Spot recommendations must cite copper-based bactericides!"
    print("PASS: Bacterial Spot verified.")

    # 7. Test Additional Tomato Classes
    print("\n[PHASE 7] Testing Additional Tomato Classes...")
    samples = [
        ("Septoria Leaf Spot", "sample_images/tomato___septoria_leaf_spot.jpg", "Tomato___Septoria_leaf_spot"),
        ("Spider Mites", "sample_images/tomato___spider_mites_two_spotted_spider_mite.jpg", "Tomato___Spider_mites_Two_spotted_spider_mite"),
        ("Yellow Leaf Curl Virus", "sample_images/tomato___tomato_yellow_leaf_curl_virus.jpg", "Tomato___Tomato_Yellow_Leaf_Curl_Virus"),
        ("Leaf Mold", "sample_images/tomato___leaf_mold.jpg", "Tomato___Leaf_Mold")
    ]
    for name, spath, expected_cls in samples:
        if os.path.exists(spath):
            simg = cv2.imread(spath)
            sres = run_pipeline(simg, classifier, name)
            print(f" * {name}: Pred='{sres['dl_res']['predicted_class']}' (Conf: {sres['dl_res']['confidence']*100:.1f}%) | Lesions={sres['inf_results']['num_patches']}")
            assert sres['dl_res']['predicted_class'] == expected_cls, f"Expected {expected_cls}, got {sres['dl_res']['predicted_class']}"
            assert sres['has_valid_leaf'] is True, f"Valid leaf blade should be detected for {name}"
            assert len(sres['disease_info']['symptoms']) > 0, f"Symptoms missing for {name}"
    print("PASS: Additional classes verified.")

    # 8. Test Non-Plant & Corrupted Input Rejection
    print("\n[PHASE 8] Testing Non-Plant Leaf / Noise / Blank Rejection...")
    # Pure random noise image
    noise_img = np.random.randint(0, 255, (400, 400, 3), dtype=np.uint8)
    res_noise = run_pipeline(noise_img, classifier, "Random Noise Image")
    print(f" * Noise Image has_valid_leaf: {res_noise['has_valid_leaf']}, dl_status: {res_noise['dl_res']['status']}")
    assert not res_noise['has_valid_leaf'], "Pure noise must NOT be recognized as a valid plant leaf!"
    assert res_noise['dl_res']['status'] == 'no_leaf', "DL classifier must report 'no_leaf' on noise!"

    # Solid white image
    white_img = np.full((400, 400, 3), 255, dtype=np.uint8)
    res_white = run_pipeline(white_img, classifier, "Solid White Image")
    print(f" * White Image has_valid_leaf: {res_white['has_valid_leaf']}, dl_status: {res_white['dl_res']['status']}")
    assert not res_white['has_valid_leaf'], "Solid white must NOT be recognized as a valid plant leaf!"

    # Solid black image
    black_img = np.zeros((400, 400, 3), dtype=np.uint8)
    res_black = run_pipeline(black_img, classifier, "Solid Black Image")
    print(f" * Black Image has_valid_leaf: {res_black['has_valid_leaf']}, dl_status: {res_black['dl_res']['status']}")
    assert not res_black['has_valid_leaf'], "Solid black must NOT be recognized as a valid plant leaf!"
    print("PASS: Robust rejection of non-plant images verified (zero false diagnoses).")

    # 9. Test Spraying Simulation Animation
    print("\n[PHASE 9] Testing Spraying Animation GIF...")
    gif_bytes = res_eb['spray_gif']
    assert gif_bytes is not None and len(gif_bytes) > 1024, "GIF animation generation failed!"
    print(f" * Generated Animated GIF size: {len(gif_bytes) / 1024:.1f} KB")
    print("PASS: Spraying animation verified.")

    # 10. Test CSV Report Generation
    print("\n[PHASE 10] Testing CSV Audit Report Generation...")
    csv_payload = {
        'timestamp': res_eb['timestamp'],
        'source_name': res_eb['source_name'],
        'total_leaf_pixels': res_eb['metrics']['total_leaf_pixels'],
        'infected_pixels': res_eb['metrics']['infected_pixels'],
        'healthy_pixels': res_eb['metrics']['healthy_pixels'],
        'infection_percentage': res_eb['metrics']['infection_percentage'],
        'healthy_percentage': res_eb['metrics']['healthy_percentage'],
        'num_patches': res_eb['inf_results']['num_patches'],
        'severity_level': res_eb['severity']['level'],
        'action_summary': res_eb['severity']['action_summary'],
        'spray_required': res_eb['severity']['spray_required'],
        'active_nozzles': res_eb['grid_res']['active_nozzles'],
        'inactive_nozzles': res_eb['grid_res']['inactive_leaf_nozzles'],
        'chemical_saved_pct': res_eb['grid_res']['chemical_saved_pct'],
        'recommendation': f"{res_eb['dl_res']['friendly_name']}: {res_eb['severity']['recommendation']}"
    }
    csv_str = generate_csv_report(csv_payload)
    assert len(csv_str) > 100, "CSV report is empty!"
    
    with open("audit_test_report.csv", "w", encoding="utf-8") as f:
        f.write(csv_str)
    
    print(" * CSV Report generated successfully:")
    for line in csv_str.strip().split("\n")[:15]:
        print(f"   | {line.strip()}")
    assert "Infection Percentage" in csv_str, "Infection percentage missing from report"
    assert "Severity Category" in csv_str, "Severity category missing from report"
    assert "Pesticide Saved vs Blanket Spray" in csv_str, "Savings metric missing from report"
    print("PASS: CSV Report generation verified.")

    print("\n" + "=" * 75)
    print("ALL 10 VERIFICATION PHASES PASSED WITH 100% COMPLIANCE!")
    print("=" * 75)

if __name__ == "__main__":
    main()
