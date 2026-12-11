"""
Integration test suite for app pipeline and edge case handling.
"""

import os
import cv2
import numpy as np
from app import run_cv_pipeline

def test_pipeline_integration():
    print("\n--- Testing Standard Samples via app.run_cv_pipeline ---")
    samples = [
        ("Healthy", "sample_images/healthy_leaf.png"),
        ("Mild", "sample_images/mild_infection_leaf.png"),
        ("Moderate", "sample_images/moderate_infection_leaf.png"),
        ("Severe", "sample_images/severe_infection_leaf.png")
    ]
    for label, path in samples:
        img = cv2.imread(path)
        assert img is not None
        res = run_cv_pipeline(img, label)
        assert res is not None
        assert 'metrics' in res
        assert 'severity' in res
        assert 'spray_res' in res
        assert 'grid_res' in res
        print(f"[PASS] {label}: Area={res['metrics']['total_leaf_pixels']}px, Infection={res['metrics']['infection_percentage']}%, Severity={res['severity']['level']}, Saved={res['grid_res']['chemical_saved_pct']}%")

    print("\n--- Testing Edge Case: Blank White Image (No Leaf) ---")
    blank_white = np.full((500, 500, 3), 255, dtype=np.uint8)
    res_blank = run_cv_pipeline(blank_white, "Blank_White")
    assert res_blank is not None
    assert res_blank['metrics']['infection_percentage'] == 0.0
    print(f"[PASS] Blank White: Handled gracefully without crash -> Infection={res_blank['metrics']['infection_percentage']}%, Severity={res_blank['severity']['level']}")

    print("\n--- Testing Edge Case: Black Image (No Leaf) ---")
    blank_black = np.zeros((500, 500, 3), dtype=np.uint8)
    res_black = run_cv_pipeline(blank_black, "Blank_Black")
    assert res_black is not None
    assert res_black['metrics']['infection_percentage'] == 0.0
    print(f"[PASS] Blank Black: Handled gracefully without crash -> Infection={res_black['metrics']['infection_percentage']}%, Severity={res_black['severity']['level']}")

    print("\n--- All Integration Tests Passed Successfully! ---")

if __name__ == "__main__":
    test_pipeline_integration()
