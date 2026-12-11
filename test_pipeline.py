"""
Comprehensive pipeline verification test for Plant Infection Detection.
Runs the entire image processing, segmentation, detection, and spraying simulation pipeline
across genuine PlantVillage tomato leaf specimens and baseline samples.
"""

import os
import cv2
from modules.preprocessing import preprocess_pipeline
from modules.leaf_segmentation import segment_leaf_from_background
from modules.infection_detection import detect_infected_regions
from modules.area_calculation import calculate_leaf_metrics
from modules.severity_classification import classify_severity
from modules.spraying_simulation import generate_spray_map, simulate_nozzle_grid, generate_spray_animation_frames
from utils.image_utils import create_spray_animation_gif
from utils.report_utils import generate_csv_report

def test_all_samples():
    # 1. Genuine PlantVillage Tomato Leaf Specimens
    plantvillage_samples = [
        ("Tomato Healthy 1", "sample_images/tomato_healthy_1.jpg"),
        ("Tomato Healthy 2", "sample_images/tomato_healthy_2.jpg"),
        ("Tomato Healthy 3", "sample_images/tomato_healthy_3.jpg"),
        ("Tomato Bacterial Spot", "sample_images/tomato_bacterial_spot.jpg"),
        ("Tomato Early Blight", "sample_images/tomato_early_blight.jpg"),
        ("Tomato Late Blight", "sample_images/tomato_late_blight.jpg"),
        ("Tomato Septoria Leaf Spot", "sample_images/tomato_septoria_leaf_spot.jpg"),
        ("Tomato Yellow Leaf Curl", "sample_images/tomato_yellow_leaf_curl.jpg"),
    ]

    # 2. Baseline Benchmark Specimens
    benchmark_samples = [
        ("Baseline Healthy", "sample_images/healthy_leaf.png"),
        ("Baseline Mild", "sample_images/mild_infection_leaf.png"),
        ("Baseline Moderate", "sample_images/moderate_infection_leaf.png"),
        ("Baseline Severe", "sample_images/severe_infection_leaf.png")
    ]

    all_test_sets = [
        ("GENUINE PLANTVILLAGE DATASET SPECIMENS", plantvillage_samples),
        ("BASELINE BENCHMARK SPECIMENS", benchmark_samples)
    ]

    print("\n================== PLANTCARE AI COMPREHENSIVE PIPELINE TEST ==================")

    for set_title, sample_list in all_test_sets:
        print(f"\n--- {set_title} ---")
        for label, path in sample_list:
            assert os.path.exists(path), f"Sample image missing: {path}"
            bgr = cv2.imread(path)
            assert bgr is not None and bgr.size > 0, f"Failed to read image {path}"

            # 1. Preprocessing
            prep = preprocess_pipeline(bgr, target_size=(500, 500), filter_type="gaussian", kernel_size=5)
            
            # 2. Leaf Segmentation (ExG + Foliage HSV)
            leaf_mask, leaf_isolated, contours = segment_leaf_from_background(prep['original'], prep['hsv'])
            assert leaf_mask is not None and cv2.countNonZero(leaf_mask) > 0, f"Leaf mask failed for {label}"

            # 3. Infection Detection (Dual-range HSV chlorosis & necrosis)
            inf_results = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)

            # 4. Area Calculation
            metrics = calculate_leaf_metrics(leaf_mask, inf_results['cleaned_mask'])

            # 5. Severity Classification
            severity = classify_severity(metrics['infection_percentage'])

            # 6. Spraying Simulation & 8x8 Nozzle Boom Matrix
            spray_res = generate_spray_map(prep['original'], leaf_mask, inf_results['cleaned_mask'], inf_results['bounding_boxes'])
            grid_res = simulate_nozzle_grid(leaf_mask, inf_results['cleaned_mask'], grid_rows=8, grid_cols=8)

            # 7. Animated Mist GIF & CSV Report
            anim_frames = generate_spray_animation_frames(spray_res['spray_overlay_bgr'], spray_res['nozzle_targets'], num_frames=4)
            gif_bytes = create_spray_animation_gif(anim_frames)

            record = {
                'source_name': label,
                'total_leaf_pixels': metrics['total_leaf_pixels'],
                'infected_pixels': metrics['infected_pixels'],
                'healthy_pixels': metrics['healthy_pixels'],
                'infection_percentage': metrics['infection_percentage'],
                'healthy_percentage': metrics['healthy_percentage'],
                'num_patches': inf_results['num_patches'],
                'severity_level': severity['level'],
                'action_summary': severity['action_summary'],
                'spray_required': severity['spray_required'],
                'active_nozzles': grid_res['active_nozzles'],
                'inactive_nozzles': grid_res['inactive_leaf_nozzles'],
                'chemical_saved_pct': grid_res['chemical_saved_pct'],
                'recommendation': severity['recommendation']
            }
            csv_text = generate_csv_report(record)

            print(f"[✓] {label:26} | Leaf: {metrics['total_leaf_pixels']:6} px | Inf: {metrics['infected_pixels']:5} px ({metrics['infection_percentage']:5.1f}%) | Severity: {severity['level']:18} | Chemical Saved: {grid_res['chemical_saved_pct']:5.1f}%")

    print("\n================== ALL 12 SPECIMENS PASSED VERIFICATION! ==================\n")

if __name__ == "__main__":
    test_all_samples()
