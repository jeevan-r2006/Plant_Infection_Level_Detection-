"""
Stage 2 CEP Experimental Benchmark & Visualization Script (SIH25015).
Compares Stage 1 Baseline vs. Alternative A vs. Alternative B (Selected CEP Method)
across Normal and Challenging Conditions (Cast Shadows, Low Illumination,
Complex Soil Backgrounds, Overlapping Leaves) using real PlantVillage & benchmark images.

Outputs:
  - model/cep_benchmark_results.json
  - report_assets/cep_comparison_visual_color.png
  - report_assets/cep_metrics_chart_color.png
  - report_assets/cep_architecture_diagram_color.png
"""

import os
import json
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from modules.preprocessing import preprocess_pipeline
from modules.leaf_segmentation import segment_leaf_from_background
from modules.infection_detection import detect_infected_regions
from modules.area_calculation import calculate_leaf_metrics
from modules.spraying_simulation import simulate_nozzle_grid
from modules.cep_robust_segmentation import (
    segment_leaf_alternative_a,
    detect_infected_alternative_a,
    segment_leaf_cep_robust,
    detect_infected_cep_robust,
)


def compute_iou(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    a = mask_a > 0
    b = mask_b > 0
    union = np.logical_or(a, b).sum()
    if union == 0:
        return 1.0
    inter = np.logical_and(a, b).sum()
    return float(inter / union)


def apply_cast_shadow(bgr_img: np.ndarray) -> np.ndarray:
    """Applies a realistic diagonal cast shadow with soft penumbra (0.35x luminance)."""
    h, w = bgr_img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dist = (0.7 * xx + 0.7 * yy) - 0.55 * (w + h) * 0.5
    alpha = np.clip(dist / 25.0, -1.0, 1.0)
    shadow_factor = 0.35 + 0.65 * (1.0 - (alpha + 1.0) * 0.5)
    out = np.clip(bgr_img.astype(np.float32) * shadow_factor[:, :, None], 0, 255).astype(np.uint8)
    return out


def apply_low_illumination(bgr_img: np.ndarray, factor: float = 0.45) -> np.ndarray:
    """Reduces ambient illumination uniformly to simulate overcast/twilight field capture."""
    return np.clip(bgr_img.astype(np.float32) * factor, 0, 255).astype(np.uint8)


def create_soil_background(h: int = 500, w: int = 500, seed: int = 42) -> np.ndarray:
    """Synthesizes a textured brown agricultural soil/mulch background."""
    rng = np.random.default_rng(seed)
    base = np.zeros((h, w, 3), dtype=np.float32)
    # BGR earthy brown tones
    base[:, :, 0] = 48
    base[:, :, 1] = 74
    base[:, :, 2] = 108
    noise_coarse = cv2.GaussianBlur(rng.normal(0, 26, (h, w)).astype(np.float32), (15, 15), 4)[:, :, None]
    noise_fine = rng.normal(0, 14, (h, w, 3)).astype(np.float32)
    soil = np.clip(base + noise_coarse + noise_fine, 15, 210).astype(np.uint8)
    # Add small dry straw/pebble specks
    for _ in range(180):
        cx = int(rng.integers(10, w - 10))
        cy = int(rng.integers(10, h - 10))
        rad = int(rng.integers(2, 7))
        col = (int(rng.integers(40, 85)), int(rng.integers(65, 115)), int(rng.integers(95, 145)))
        cv2.circle(soil, (cx, cy), rad, col, -1)
    return soil


def composite_on_soil(bgr_img: np.ndarray, ref_leaf_mask: np.ndarray, seed: int = 42) -> np.ndarray:
    """Places a segmented leaf onto a textured soil background."""
    h, w = bgr_img.shape[:2]
    soil = create_soil_background(h, w, seed=seed)
    soft_mask = cv2.GaussianBlur((ref_leaf_mask > 0).astype(np.float32), (5, 5), 1.0)[:, :, None]
    comp = (bgr_img.astype(np.float32) * soft_mask + soil.astype(np.float32) * (1.0 - soft_mask))
    return np.clip(comp, 0, 255).astype(np.uint8)


def create_overlapping_leaves(bgr1: np.ndarray, mask1: np.ndarray, bgr2: np.ndarray, mask2: np.ndarray):
    """Composites two leaves partially overlapping with an inter-leaf cast shadow seam."""
    h, w = bgr1.shape[:2]
    canvas = np.full((h, w, 3), 230, dtype=np.float32)
    # Shift leaf 1 left-up, leaf 2 right-down
    M1 = np.float32([[1, 0, -55], [0, 1, -35]])
    M2 = np.float32([[1, 0, 55], [0, 1, 35]])
    b1 = cv2.warpAffine(bgr1, M1, (w, h), borderValue=(230, 230, 230))
    m1 = cv2.warpAffine(mask1, M1, (w, h), borderValue=0)
    b2 = cv2.warpAffine(bgr2, M2, (w, h), borderValue=(230, 230, 230))
    m2 = cv2.warpAffine(mask2, M2, (w, h), borderValue=0)

    # Place leaf 1, cast shadow onto overlap zone, then place leaf 2
    m1_f = (m1 > 127).astype(np.float32)[:, :, None]
    canvas = canvas * (1.0 - m1_f) + b1.astype(np.float32) * m1_f

    # Shadow cast by leaf 2 edge onto leaf 1
    m2_dil = cv2.dilate(m2, np.ones((19, 19), np.uint8), iterations=1)
    shadow_zone = ((m2_dil > 127) & (m2 <= 127) & (m1 > 127)).astype(np.float32)[:, :, None]
    canvas = canvas * (1.0 - 0.55 * shadow_zone)

    m2_f = (m2 > 127).astype(np.float32)[:, :, None]
    canvas = canvas * (1.0 - m2_f) + b2.astype(np.float32) * m2_f

    union_mask = np.where((m1 > 127) | (m2 > 127), 255, 0).astype(np.uint8)
    return np.clip(canvas, 0, 255).astype(np.uint8), union_mask


def run_method(method_name: str, bgr_500: np.ndarray):
    t0 = time.perf_counter()
    if method_name == "baseline":
        prep = preprocess_pipeline(bgr_500, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=True)
        leaf_mask, _, _ = segment_leaf_from_background(prep['original'], prep['hsv'])
        inf_res = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
        vis = inf_res['highlighted_img']
    elif method_name == "alt_a":
        prep = preprocess_pipeline(bgr_500, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=True)
        leaf_mask, _, _ = segment_leaf_alternative_a(prep['original'], prep['hsv'])
        inf_res = detect_infected_alternative_a(prep['original'], prep['hsv'], leaf_mask)
        vis = prep['original'].copy()
        ov = vis.copy()
        ov[inf_res['cleaned_mask'] == 255] = [20, 20, 230]
        cv2.addWeighted(ov, 0.6, vis, 0.4, 0, vis)
        for bx, by, bw, bh, _ in inf_res['bounding_boxes']:
            cv2.rectangle(vis, (bx, by), (bx + bw, by + bh), (0, 180, 255), 2)
    else:  # alt_b (selected CEP)
        leaf_mask, _, _, norm_bgr = segment_leaf_cep_robust(bgr_500)
        inf_res = detect_infected_cep_robust(norm_bgr, leaf_mask)
        vis = inf_res['highlighted_img']

    dt_ms = (time.perf_counter() - t0) * 1000.0
    metrics = calculate_leaf_metrics(leaf_mask, inf_res['cleaned_mask'])
    grid = simulate_nozzle_grid(leaf_mask, inf_res['cleaned_mask'], 8, 8)
    return {
        'leaf_mask': leaf_mask,
        'inf_mask': inf_res['cleaned_mask'],
        'inf_pct': metrics['infection_percentage'],
        'patches': inf_res['num_patches'],
        'active_nozzles': grid['active_nozzles'],
        'saved_pct': grid['chemical_saved_pct'],
        'time_ms': dt_ms,
        'vis': vis,
    }


def collect_test_images():
    healthy_paths = []
    for p in ["sample_images/tomato___healthy.jpg", "sample_images/tomato_healthy_1.jpg", "sample_images/tomato_healthy_2.jpg", "sample_images/tomato_healthy_3.jpg"]:
        if os.path.exists(p):
            healthy_paths.append(p)
    test_h_dir = os.path.join("dataset", "test", "Tomato___healthy")
    if os.path.isdir(test_h_dir):
        for fn in sorted(os.listdir(test_h_dir)):
            if fn.lower().endswith((".jpg", ".jpeg", ".png")):
                healthy_paths.append(os.path.join(test_h_dir, fn))

    diseased_paths = []
    for cls in ["Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Bacterial_spot", "Tomato___Septoria_leaf_spot", "Tomato___Target_Spot"]:
        d = os.path.join("dataset", "test", cls)
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d))[:2]:
                diseased_paths.append(os.path.join(d, fn))
    return healthy_paths, diseased_paths


def generate_cep_architecture_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.axis('off')
    fig.patch.set_facecolor('#FFFFFF')

    def box(x, y, w, h, title, sub, edge, fill):
        p = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.14", edgecolor=edge, facecolor=fill, linewidth=2.0)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h * 0.64, title, ha='center', va='center', fontsize=9.8, weight='bold', color=edge)
        ax.text(x + w / 2, y + h * 0.28, sub, ha='center', va='center', fontsize=8.0, color='#1E293B')

    def arrow(x1, y1, x2, y2, col='#334155'):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(facecolor=col, edgecolor=col, width=1.6, headwidth=7, headlength=7))

    ax.text(6.0, 6.15, "Stage 2 CEP Improved Pipeline: Shadow-, Soil-, and Overlap-Robust Segmentation", ha='center', va='center', fontsize=12.5, weight='bold', color='#0F172A')

    box(0.4, 4.3, 2.3, 1.2, "1. Input Standardization", "500x500 Resize\nChallenging Field Inputs", "#1E3A8A", "#EFF6FF")
    box(3.3, 4.3, 2.7, 1.2, "2. LAB Illumination Norm", "Homomorphic L/G_sigma(L)\n+ Mild CLAHE (1.8)", "#0F766E", "#F0FDFA")
    box(6.6, 4.3, 2.5, 1.2, "3. ExGR + LAB a* Leaf", "ExGR = 3G - 2.4R - B\n+ Otsu(a*) + Hole Fill", "#15803D", "#F0FDF4")
    box(9.6, 4.3, 2.0, 1.2, "4. Watershed Split", "Distance Transform\nOverlap Separation", "#B45309", "#FFFBEB")

    arrow(2.7, 4.9, 3.3, 4.9)
    arrow(6.0, 4.9, 6.6, 4.9)
    arrow(9.1, 4.9, 9.6, 4.9)

    box(0.8, 2.1, 4.9, 1.3, "5. Chromatic Opponent Lesion Segmentation", "LAB a* (>=127) & b* (>=145) + HSV Chroma Filter\nAchromatic Shadow Suppression (max-min >= 18) + Green Exclusion", "#7C2D12", "#FFF7ED")
    box(6.3, 2.1, 4.9, 1.3, "6. Morphological Refinement & Contours", "Elliptical Open (3x3) + Close (5x5, 2x)\nArea Filter (>=15 px) + Bounding Rectangles", "#6B21A8", "#FAF5FF")

    arrow(10.6, 4.3, 3.3, 3.4)
    arrow(5.7, 2.75, 6.3, 2.75)

    box(2.2, 0.35, 7.6, 1.15, "7. Quantitative Area Metrics, Severity Triage & 8x8 Selective Nozzle Grid", "Infection % = (A_infected / A_leaf) x 100 | Reduced False Nozzles Under Shadows & Complex Soil", "#0F5132", "#ECFDF5")
    arrow(8.75, 2.1, 6.5, 1.5)

    plt.tight_layout()
    out = "report_assets/cep_architecture_diagram_color.png"
    plt.savefig(out, bbox_inches='tight', dpi=300)
    plt.close()
    print(f"[OK] Saved {out}")


def main():
    os.makedirs("report_assets", exist_ok=True)
    os.makedirs("model", exist_ok=True)

    healthy_paths, diseased_paths = collect_test_images()
    print(f"[+] Healthy test images: {len(healthy_paths)} | Diseased test images: {len(diseased_paths)}")

    methods = ["baseline", "alt_a", "alt_b"]
    results = {m: {
        "healthy_normal_fp": [], "healthy_normal_nozzles": [],
        "healthy_shadow_fp": [], "healthy_shadow_nozzles": [],
        "healthy_lowlight_fp": [], "healthy_lowlight_nozzles": [],
        "soil_leaf_iou": [], "soil_healthy_fp": [], "soil_healthy_nozzles": [],
        "overlap_leaf_iou": [], "overlap_healthy_fp": [], "overlap_nozzles": [],
        "diseased_normal_inf": [], "diseased_shadow_inf": [],
        "times_ms": []
    } for m in methods}

    # 1. Evaluate Healthy Images across Normal, Cast Shadow, Low Illumination, Soil Background
    clean_masks = []
    clean_imgs = []
    for idx, p in enumerate(healthy_paths):
        raw = cv2.imread(p)
        bgr_500 = preprocess_pipeline(raw, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=False)['original']
        # Reference clean mask from clean background via baseline/exg
        prep0 = preprocess_pipeline(raw, target_size=(500, 500))
        ref_mask, _, _ = segment_leaf_from_background(prep0['original'], prep0['hsv'])
        clean_masks.append(ref_mask)
        clean_imgs.append(bgr_500)

        shadow_img = apply_cast_shadow(bgr_500)
        low_img = apply_low_illumination(bgr_500, 0.45)
        soil_img = composite_on_soil(bgr_500, ref_mask, seed=100 + idx)

        for m in methods:
            r_norm = run_method(m, bgr_500)
            r_shad = run_method(m, shadow_img)
            r_low = run_method(m, low_img)
            r_soil = run_method(m, soil_img)

            results[m]["healthy_normal_fp"].append(r_norm["inf_pct"])
            results[m]["healthy_normal_nozzles"].append(r_norm["active_nozzles"])
            results[m]["healthy_shadow_fp"].append(r_shad["inf_pct"])
            results[m]["healthy_shadow_nozzles"].append(r_shad["active_nozzles"])
            results[m]["healthy_lowlight_fp"].append(r_low["inf_pct"])
            results[m]["healthy_lowlight_nozzles"].append(r_low["active_nozzles"])
            results[m]["soil_leaf_iou"].append(compute_iou(r_soil["leaf_mask"], ref_mask) * 100.0)
            results[m]["soil_healthy_fp"].append(r_soil["inf_pct"])
            results[m]["soil_healthy_nozzles"].append(r_soil["active_nozzles"])
            results[m]["times_ms"].extend([r_norm["time_ms"], r_shad["time_ms"], r_low["time_ms"], r_soil["time_ms"]])

    # 2. Evaluate Overlapping Healthy Leaves (4 pairs)
    overlap_vis_sample = None
    for i in range(0, min(len(clean_imgs) - 1, 6), 1):
        ov_img, ov_ref_mask = create_overlapping_leaves(clean_imgs[i], clean_masks[i], clean_imgs[i + 1], clean_masks[i + 1])
        for m in methods:
            r_ov = run_method(m, ov_img)
            results[m]["overlap_leaf_iou"].append(compute_iou(r_ov["leaf_mask"], ov_ref_mask) * 100.0)
            results[m]["overlap_healthy_fp"].append(r_ov["inf_pct"])
            results[m]["overlap_nozzles"].append(r_ov["active_nozzles"])
            results[m]["times_ms"].append(r_ov["time_ms"])
        if i == 0:
            overlap_vis_sample = ov_img

    # 3. Evaluate Diseased Leaves under Normal vs Cast Shadow (Retention Consistency)
    for p in diseased_paths:
        raw = cv2.imread(p)
        bgr_500 = preprocess_pipeline(raw, target_size=(500, 500), apply_enhancement=False)['original']
        shad = apply_cast_shadow(bgr_500)
        for m in methods:
            r_d = run_method(m, bgr_500)
            r_ds = run_method(m, shad)
            results[m]["diseased_normal_inf"].append(r_d["inf_pct"])
            results[m]["diseased_shadow_inf"].append(r_ds["inf_pct"])
            results[m]["times_ms"].extend([r_d["time_ms"], r_ds["time_ms"]])

    # 4. Also evaluate synthetic mild & moderate leaves under Cast Shadow
    mild_raw = cv2.imread("sample_images/mild_infection_leaf.png")
    mod_raw = cv2.imread("sample_images/moderate_infection_leaf.png")
    synth_benchmarks = {}
    for label, img, gt_pct in [("Mild (GT 4.14%)", mild_raw, 4.14), ("Moderate (GT 20.28%)", mod_raw, 20.28)]:
        shad_s = apply_cast_shadow(img)
        synth_benchmarks[label] = {}
        for m in methods:
            r_clean = run_method(m, img)
            r_sh = run_method(m, shad_s)
            synth_benchmarks[label][m] = {
                "clean_pct": r_clean["inf_pct"],
                "shadow_pct": r_sh["inf_pct"],
                "clean_nozzles": r_clean["active_nozzles"],
                "shadow_nozzles": r_sh["active_nozzles"],
                "clean_saved": r_clean["saved_pct"],
                "shadow_saved": r_sh["saved_pct"],
            }

    # Summarize averages and record per-sample tables
    per_sample_healthy = []
    for idx, p in enumerate(healthy_paths):
        per_sample_healthy.append({
            "image": os.path.basename(p),
            "base_shadow_fp": round(results["baseline"]["healthy_shadow_fp"][idx], 2),
            "alta_shadow_fp": round(results["alt_a"]["healthy_shadow_fp"][idx], 2),
            "altb_shadow_fp": round(results["alt_b"]["healthy_shadow_fp"][idx], 2),
            "base_soil_iou": round(results["baseline"]["soil_leaf_iou"][idx], 2),
            "alta_soil_iou": round(results["alt_a"]["soil_leaf_iou"][idx], 2),
            "altb_soil_iou": round(results["alt_b"]["soil_leaf_iou"][idx], 2),
            "base_soil_fp": round(results["baseline"]["soil_healthy_fp"][idx], 2),
            "altb_soil_fp": round(results["alt_b"]["soil_healthy_fp"][idx], 2),
        })

    per_sample_diseased = []
    for idx, p in enumerate(diseased_paths):
        per_sample_diseased.append({
            "image": os.path.basename(p),
            "base_clean": round(results["baseline"]["diseased_normal_inf"][idx], 2),
            "base_shadow": round(results["baseline"]["diseased_shadow_inf"][idx], 2),
            "alta_clean": round(results["alt_a"]["diseased_normal_inf"][idx], 2),
            "alta_shadow": round(results["alt_a"]["diseased_shadow_inf"][idx], 2),
            "altb_clean": round(results["alt_b"]["diseased_normal_inf"][idx], 2),
            "altb_shadow": round(results["alt_b"]["diseased_shadow_inf"][idx], 2),
        })

    summary = {}
    for m in methods:
        d_norm = np.array(results[m]["diseased_normal_inf"])
        d_shad = np.array(results[m]["diseased_shadow_inf"])
        summary[m] = {
            "healthy_normal_fp_pct": round(float(np.mean(results[m]["healthy_normal_fp"])), 2),
            "healthy_normal_nozzles": round(float(np.mean(results[m]["healthy_normal_nozzles"])), 2),
            "healthy_shadow_fp_pct": round(float(np.mean(results[m]["healthy_shadow_fp"])), 2),
            "healthy_shadow_nozzles": round(float(np.mean(results[m]["healthy_shadow_nozzles"])), 2),
            "healthy_lowlight_fp_pct": round(float(np.mean(results[m]["healthy_lowlight_fp"])), 2),
            "healthy_lowlight_nozzles": round(float(np.mean(results[m]["healthy_lowlight_nozzles"])), 2),
            "soil_leaf_iou_pct": round(float(np.mean(results[m]["soil_leaf_iou"])), 2),
            "soil_healthy_fp_pct": round(float(np.mean(results[m]["soil_healthy_fp"])), 2),
            "soil_healthy_nozzles": round(float(np.mean(results[m]["soil_healthy_nozzles"])), 2),
            "overlap_leaf_iou_pct": round(float(np.mean(results[m]["overlap_leaf_iou"])), 2),
            "overlap_healthy_fp_pct": round(float(np.mean(results[m]["overlap_healthy_fp"])), 2),
            "overlap_nozzles": round(float(np.mean(results[m]["overlap_nozzles"])), 2),
            "diseased_shadow_mae_pct": round(float(np.mean(np.abs(d_shad - d_norm))), 2),
            "mean_time_ms": round(float(np.mean(results[m]["times_ms"])), 2),
        }

    payload = {
        "num_healthy_images": len(healthy_paths),
        "num_diseased_images": len(diseased_paths),
        "num_overlap_pairs": min(len(clean_imgs) - 1, 6),
        "summary": summary,
        "synthetic_shadow_benchmarks": synth_benchmarks,
        "per_sample_healthy": per_sample_healthy,
        "per_sample_diseased": per_sample_diseased,
    }
    with open("model/cep_benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4)

    print("\n--- MEASURED CEP BENCHMARK SUMMARY ---")
    print(json.dumps(payload, indent=2))

    # 5. Generate Visual Comparison Figure (Cast Shadow, Soil Background, Overlapping Leaves)
    h0 = clean_imgs[0]
    m0 = clean_masks[0]
    cases = [
        ("Cast Shadow\n(Healthy Leaf)", apply_cast_shadow(h0)),
        ("Complex Soil\nBackground", composite_on_soil(h0, m0, seed=100)),
        ("Overlapping\nLeaves + Seam", overlap_vis_sample),
    ]
    fig, axes = plt.subplots(3, 4, figsize=(13.5, 10.0), dpi=250)
    fig.patch.set_facecolor("#FFFFFF")
    col_titles = ["Challenging Input", "Stage 1 Baseline", "Alternative A (ExG-Otsu)", "CEP Improved (LAB + ExGR + WS)"]

    for r_i, (lbl, inp) in enumerate(cases):
        r_b = run_method("baseline", inp)
        r_a = run_method("alt_a", inp)
        r_c = run_method("alt_b", inp)
        panels = [
            (cv2.cvtColor(inp, cv2.COLOR_BGR2RGB), None),
            (cv2.cvtColor(r_b["vis"], cv2.COLOR_BGR2RGB), f"FP: {r_b['inf_pct']}% | Nz: {r_b['active_nozzles']}"),
            (cv2.cvtColor(r_a["vis"], cv2.COLOR_BGR2RGB), f"FP: {r_a['inf_pct']}% | Nz: {r_a['active_nozzles']}"),
            (cv2.cvtColor(r_c["vis"], cv2.COLOR_BGR2RGB), f"FP: {r_c['inf_pct']}% | Nz: {r_c['active_nozzles']}"),
        ]
        for c_i, (img, sub) in enumerate(panels):
            ax = axes[r_i, c_i]
            ax.imshow(img)
            ax.set_xticks([])
            ax.set_yticks([])
            if r_i == 0:
                ax.set_title(col_titles[c_i], fontsize=10.5, fontweight="bold", color="#1E3A5F", pad=8)
            if c_i == 0:
                ax.set_ylabel(lbl, fontsize=9.5, fontweight="bold", color="#0F172A", labelpad=8)
            if sub:
                ax.set_xlabel(sub, fontsize=8.5, fontweight="bold", color="#B91C1C" if c_i == 1 else "#0F5132")

    plt.tight_layout()
    plt.savefig("report_assets/cep_comparison_visual_color.png", bbox_inches="tight", dpi=250)
    plt.close()
    print("[OK] Saved report_assets/cep_comparison_visual_color.png")

    # 6. Generate Quantitative Bar Chart
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=250)
    fig.patch.set_facecolor("#FFFFFF")

    cats = ["Normal\nHealthy", "Cast\nShadow", "Low\nLight", "Soil\nBackground", "Overlapping\nLeaves"]
    x = np.arange(len(cats))
    w_bar = 0.25
    b_vals = [summary["baseline"]["healthy_normal_fp_pct"], summary["baseline"]["healthy_shadow_fp_pct"], summary["baseline"]["healthy_lowlight_fp_pct"], summary["baseline"]["soil_healthy_fp_pct"], summary["baseline"]["overlap_healthy_fp_pct"]]
    a_vals = [summary["alt_a"]["healthy_normal_fp_pct"], summary["alt_a"]["healthy_shadow_fp_pct"], summary["alt_a"]["healthy_lowlight_fp_pct"], summary["alt_a"]["soil_healthy_fp_pct"], summary["alt_a"]["overlap_healthy_fp_pct"]]
    c_vals = [summary["alt_b"]["healthy_normal_fp_pct"], summary["alt_b"]["healthy_shadow_fp_pct"], summary["alt_b"]["healthy_lowlight_fp_pct"], summary["alt_b"]["soil_healthy_fp_pct"], summary["alt_b"]["overlap_healthy_fp_pct"]]

    ax1.bar(x - w_bar, b_vals, w_bar, label="Stage 1 Baseline", color="#DC2626")
    ax1.bar(x, a_vals, w_bar, label="Alternative A (ExG-Otsu)", color="#D97706")
    ax1.bar(x + w_bar, c_vals, w_bar, label="CEP Improved (LAB+ExGR+WS)", color="#15803D")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.5)
    ax1.set_ylabel("False Positive Infected Area (%)", fontsize=9.5, fontweight="bold")
    ax1.set_title("False Lesion Detection on Healthy Foliage (Lower is Better)", fontsize=10, fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    metrics2 = ["Soil Leaf\nIoU (%)", "Overlap Leaf\nIoU (%)", "Frame Time\n(ms)"]
    x2 = np.arange(len(metrics2))
    b_m2 = [summary["baseline"]["soil_leaf_iou_pct"], summary["baseline"]["overlap_leaf_iou_pct"], summary["baseline"]["mean_time_ms"]]
    a_m2 = [summary["alt_a"]["soil_leaf_iou_pct"], summary["alt_a"]["overlap_leaf_iou_pct"], summary["alt_a"]["mean_time_ms"]]
    c_m2 = [summary["alt_b"]["soil_leaf_iou_pct"], summary["alt_b"]["overlap_leaf_iou_pct"], summary["alt_b"]["mean_time_ms"]]

    ax2.bar(x2 - w_bar, b_m2, w_bar, label="Stage 1 Baseline", color="#DC2626")
    ax2.bar(x2, a_m2, w_bar, label="Alternative A (ExG-Otsu)", color="#D97706")
    ax2.bar(x2 + w_bar, c_m2, w_bar, label="CEP Improved (LAB+ExGR+WS)", color="#15803D")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(metrics2, fontsize=9)
    ax2.set_ylabel("Value (% IoU / ms)", fontsize=9.5, fontweight="bold")
    ax2.set_title("Leaf Segmentation IoU vs. Processing Latency Trade-off", fontsize=10, fontweight="bold")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig("report_assets/cep_metrics_chart_color.png", bbox_inches="tight", dpi=250)
    plt.close()
    print("[OK] Saved report_assets/cep_metrics_chart_color.png")

    generate_cep_architecture_diagram()
    generate_cep_intermediate_stages(clean_imgs[0], clean_masks[0])


def generate_cep_intermediate_stages(bgr_500: np.ndarray, ref_mask: np.ndarray):
    """Generates an 8-panel figure of intermediate CEP processing stages on a soil+shadow leaf."""
    from modules.cep_robust_segmentation import _normalize_illumination_lab
    soil_shadow = apply_cast_shadow(composite_on_soil(bgr_500, ref_mask, seed=100))

    lab_orig = cv2.cvtColor(soil_shadow, cv2.COLOR_BGR2LAB)
    norm_bgr = _normalize_illumination_lab(soil_shadow, sigma=35.0)
    lab_norm = cv2.cvtColor(norm_bgr, cv2.COLOR_BGR2LAB)

    b, g, r = cv2.split(norm_bgr.astype(np.float32))
    exgr = 3.0 * g - 2.4 * r - b
    exgr_mask = (exgr > 10.0).astype(np.uint8) * 255
    _, a_otsu = cv2.threshold(lab_norm[:, :, 1], 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    leaf_mask, _, _, _ = segment_leaf_cep_robust(soil_shadow)
    dist = cv2.distanceTransform(leaf_mask, cv2.DIST_L2, 5)
    rgb_max = np.max(norm_bgr, axis=2).astype(np.int16)
    rgb_min = np.min(norm_bgr, axis=2).astype(np.int16)
    chroma = ((rgb_max - rgb_min) >= 18).astype(np.uint8) * 255
    inf_res = detect_infected_cep_robust(norm_bgr, leaf_mask)

    fig, axes = plt.subplots(2, 4, figsize=(13.5, 6.8), dpi=250)
    fig.patch.set_facecolor("#FFFFFF")
    panels = [
        ("1. Soil + Cast Shadow Input", cv2.cvtColor(soil_shadow, cv2.COLOR_BGR2RGB), None),
        ("2. Raw LAB Luminance (L)", lab_orig[:, :, 0], "gray"),
        ("3. Normalized Luminance (L_norm)", lab_norm[:, :, 0], "gray"),
        ("4. ExGR Vegetation (3G-2.4R-B)", exgr_mask, "gray"),
        ("5. LAB a* Otsu (Green vs Soil)", a_otsu, "gray"),
        ("6. Distance Transform + Leaf Mask", dist, "viridis"),
        ("7. Chroma Gate (max-min >= 18)", chroma, "gray"),
        (f"8. Final CEP Output ({inf_res['num_patches']} patches)", cv2.cvtColor(inf_res["highlighted_img"], cv2.COLOR_BGR2RGB), None),
    ]
    for idx, (title, img, cmap) in enumerate(panels):
        ax = axes[idx // 4, idx % 4]
        ax.imshow(img, cmap=cmap)
        ax.set_title(title, fontsize=9.2, fontweight="bold", color="#1E3A5F", pad=6)
        ax.set_xticks([])
        ax.set_yticks([])

    plt.tight_layout()
    out = "report_assets/cep_intermediate_stages_color.png"
    plt.savefig(out, bbox_inches="tight", dpi=250)
    plt.close()
    print(f"[OK] Saved {out}")


if __name__ == "__main__":
    main()
