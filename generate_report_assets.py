"""
Script to generate publication-quality figures, charts, and architectural diagrams
for the SIH25015 Academic Project Report.
"""

import os
import cv2
import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Ensure output directory exists
ASSETS_DIR = "report_assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

# Set consistent matplotlib styling
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

def generate_architecture_diagram():
    """Generates the System Architecture & Workflow Flowchart."""
    fig, ax = plt.subplots(figsize=(12, 7), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis('off')

    # Color palette
    c_blue = '#1E3A8A'
    c_green = '#15803D'
    c_amber = '#B45309'
    c_purple = '#6B21A8'
    c_teal = '#0F766E'
    c_bg = '#F8FAFC'

    # Background canvas
    fig.patch.set_facecolor('#FFFFFF')

    # Helper function for drawing rounded boxes
    def draw_box(x, y, w, h, title, subtitle, color, fill_color='#F1F5F9'):
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.1,rounding_size=0.15",
            edgecolor=color, facecolor=fill_color,
            linewidth=2.0
        )
        ax.add_patch(box)
        ax.text(x + w/2, y + h*0.62, title, ha='center', va='center', fontsize=10.5, weight='bold', color=color)
        ax.text(x + w/2, y + h*0.28, subtitle, ha='center', va='center', fontsize=8.2, color='#334155')

    def draw_arrow(x1, y1, x2, y2, color='#475569', label=None):
        ax.annotate(
            '', xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(facecolor=color, edgecolor=color, width=1.8, headwidth=7, headlength=7, shrink=0.05)
        )
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 0.15, label, ha='center', va='bottom', fontsize=7.8, color=color, weight='bold')

    # Title
    ax.text(6, 6.65, "SIH25015: Hybrid Computer Vision & Deep Learning Architecture", 
            ha='center', va='center', fontsize=13, weight='bold', color='#0F172A')

    # Level 1: Input Acquisition
    draw_box(0.5, 4.8, 2.5, 1.2, "1. Image Acquisition", "File Upload (JPG/PNG)\nLive Camera Stream", c_blue, '#EFF6FF')

    # Level 2: Preprocessing
    draw_box(3.6, 4.8, 2.5, 1.2, "2. Preprocessing", "500x500 Standardization\nGaussian Blur + CLAHE", c_teal, '#F0FDFA')
    draw_arrow(3.0, 5.4, 3.6, 5.4)

    # Branch 1: Deep Learning Stream
    draw_box(7.0, 5.5, 4.5, 1.0, "3A. Deep Learning Classification (MobileNetV3)", "10 Tomato Classes | Softmax Confidence | Uncertainty Gate", c_purple, '#FAF5FF')
    draw_arrow(6.1, 5.7, 7.0, 6.0, c_purple, "RGB Tensor")

    # Branch 2: Classical CV Spatial Stream
    draw_box(7.0, 4.1, 4.5, 1.1, "3B. OpenCV Spatial Lesion Segmentation", "ExG Leaf Masking | HSV Chlorosis/Necrosis | Contour Bounding", c_green, '#F0FDF4')
    draw_arrow(6.1, 5.1, 7.0, 4.65, c_green, "BGR / HSV")

    # Level 4: Quantitative Synthesis & Severity Classification
    draw_box(2.2, 2.2, 7.6, 1.15, "4. Precision Analytical Synthesis & Severity Triage", "Pixel Counting: Total Leaf vs Infected Area | Infection % = (Infected / Leaf) * 100\nTiers: Healthy (<1.5%), Mild (1.5-10%), Moderate (10-30%), Severe (>30%)", c_amber, '#FFFBEB')
    draw_arrow(9.2, 5.5, 7.5, 3.35, c_purple)
    draw_arrow(9.2, 4.1, 5.5, 3.35, c_green)

    # Level 5: Dual Output Actions
    draw_box(0.5, 0.4, 5.2, 1.2, "5A. Targeted Spraying Simulation", "8x8 Solenoid Nozzle Matrix (Selective ON/OFF)\nUp to 83.5% Chemical Savings vs Blanket Spray", c_green, '#F0FDF4')
    draw_arrow(4.0, 2.2, 3.1, 1.6, c_green)

    draw_box(6.3, 0.4, 5.2, 1.2, "5B. Agronomic Protocol & Audit Report", "Pathogen Etiology | Cultural Hygiene | Verified Chemicals\nCSV Diagnostic Audit Sheet & 6-Panel PNG", c_blue, '#EFF6FF')
    draw_arrow(6.0, 2.2, 7.9, 1.6, c_blue)

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "architecture_workflow_diagram.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created architecture diagram: {output_path}")

def generate_pipeline_comparison_figure():
    """Generates the 6-panel Computer Vision processing pipeline visual."""
    from modules.preprocessing import preprocess_pipeline
    from modules.leaf_segmentation import segment_leaf_from_background
    from modules.infection_detection import detect_infected_regions
    from modules.spraying_simulation import generate_spray_map

    eb_path = "sample_images/tomato___early_blight.jpg"
    if not os.path.exists(eb_path):
        print(f"[!] Warning: {eb_path} not found")
        return

    bgr = cv2.imread(eb_path)
    prep = preprocess_pipeline(bgr, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=True)
    leaf_mask, _, _ = segment_leaf_from_background(prep['original'], prep['hsv'])
    inf_res = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
    spray_res = generate_spray_map(prep['original'], leaf_mask, inf_res['cleaned_mask'], inf_res['bounding_boxes'])

    fig, axes = plt.subplots(2, 3, figsize=(13, 8.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    stages = [
        ("1. Original Plant Leaf Input", prep['rgb'], None),
        ("2. Preprocessed (Gaussian + CLAHE)", cv2.cvtColor(prep['enhanced'], cv2.COLOR_BGR2RGB), None),
        ("3. Segmented Leaf Mask (ExG Index)", leaf_mask, 'gray'),
        ("4. Suspected Infected Mask (Dual-HSV)", inf_res['cleaned_mask'], 'gray'),
        ("5. Bounded Lesion Contours", cv2.cvtColor(inf_res['highlighted_img'], cv2.COLOR_BGR2RGB), None),
        ("6. Targeted Micro-Nozzle Spray Map", cv2.cvtColor(spray_res['spray_overlay_bgr'], cv2.COLOR_BGR2RGB), None)
    ]

    for ax, (title, img, cmap) in zip(axes.flat, stages):
        if cmap:
            ax.imshow(img, cmap=cmap)
        else:
            ax.imshow(img)
        ax.set_title(title, fontsize=11, weight='bold', color='#15803D', pad=8)
        ax.axis('off')

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "pipeline_stages_figure.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created pipeline stages figure: {output_path}")

def generate_spray_grid_visualization():
    """Generates the 8x8 Boom Nozzle Matrix simulation heatmap figure."""
    from modules.preprocessing import preprocess_pipeline
    from modules.leaf_segmentation import segment_leaf_from_background
    from modules.infection_detection import detect_infected_regions
    from modules.spraying_simulation import simulate_nozzle_grid

    mod_path = "sample_images/moderate_infection_leaf.png"
    if not os.path.exists(mod_path):
        mod_path = "sample_images/tomato___bacterial_spot.jpg"

    bgr = cv2.imread(mod_path)
    prep = preprocess_pipeline(bgr, target_size=(500, 500))
    leaf_mask, _, _ = segment_leaf_from_background(prep['original'], prep['hsv'])
    inf_res = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
    grid_res = simulate_nozzle_grid(leaf_mask, inf_res['cleaned_mask'], grid_rows=8, grid_cols=8)

    fig, ax = plt.subplots(figsize=(6, 5.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    grid = grid_res['grid_status']
    cmap_custom = plt.matplotlib.colors.ListedColormap(['#F1F5F9', '#BBF7D0', '#EF4444'])
    bounds = [-1.5, -0.5, 0.5, 1.5]
    norm = plt.matplotlib.colors.BoundaryNorm(bounds, cmap_custom.N)

    ax.imshow(grid, cmap=cmap_custom, norm=norm)
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.set_xticklabels([f"C{c+1}" for c in range(8)], fontsize=8.5, weight='bold')
    ax.set_yticklabels([f"R{r+1}" for r in range(8)], fontsize=8.5, weight='bold')
    ax.grid(color='#CBD5E1', linestyle='-', linewidth=0.8)

    for r in range(8):
        for c in range(8):
            val = grid[r, c]
            txt = "ON" if val == 1 else ("OFF" if val == 0 else "")
            color = "white" if val == 1 else ("#166534" if val == 0 else "#94A3B8")
            ax.text(c, r, txt, ha='center', va='center', color=color, fontsize=8.5, weight='bold')

    ax.set_title(
        f"8x8 Agricultural Boom Micro-Nozzle Matrix\n"
        f"Active Firing: {grid_res['active_nozzles']} | Protected (OFF): {grid_res['inactive_leaf_nozzles']} | Chemical Saved: {grid_res['chemical_saved_pct']}%",
        fontsize=10.5, weight='bold', color='#1E293B', pad=10
    )

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "spray_grid_visualization.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created spray grid visualization: {output_path}")

def generate_performance_metrics_chart():
    """Generates the class-wise accuracy, precision, recall, and F1 bar chart."""
    metrics_path = "model/evaluation_metrics.json"
    if not os.path.exists(metrics_path):
        print(f"[!] Warning: {metrics_path} not found")
        return

    with open(metrics_path, "r") as f:
        data = json.load(f)

    class_metrics = data.get("detailed_class_metrics", {})
    if not class_metrics:
        print("[!] No detailed_class_metrics found.")
        return

    classes = [c for c in class_metrics.keys() if isinstance(class_metrics[c], dict) and c.startswith("Tomato___")]
    short_names = [c.replace("Tomato___", "").replace("_", " ") for c in classes]
    precision = [class_metrics[c]['precision'] * 100 for c in classes]
    recall = [class_metrics[c]['recall'] * 100 for c in classes]
    f1 = [class_metrics[c]['f1-score'] * 100 for c in classes]

    x = np.arange(len(classes))
    width = 0.26

    fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    rects1 = ax.bar(x - width, precision, width, label='Precision (%)', color='#2563EB', edgecolor='none')
    rects2 = ax.bar(x, recall, width, label='Recall (%)', color='#16A34A', edgecolor='none')
    rects3 = ax.bar(x + width, f1, width, label='F1-Score (%)', color='#D97706', edgecolor='none')

    ax.set_ylabel('Percentage (%)', fontsize=11, weight='bold', color='#1E293B')
    ax.set_title(
        f'MobileNetV3-Small Classification Performance on Independent Test Split\n'
        f'Overall Test Accuracy: {data.get("test_accuracy")}% | Macro Precision: {data.get("macro_precision")}% | Macro Recall: {data.get("macro_recall")}% | Macro F1: {data.get("macro_f1_score")}%',
        fontsize=11.5, weight='bold', color='#0F172A', pad=12
    )
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, rotation=35, ha='right', fontsize=8.5, weight='bold')
    ax.set_ylim(0, 115)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(frameon=True, facecolor='#F8FAFC', edgecolor='#E2E8F0', fontsize=9.5)

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "performance_metrics_chart.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created performance metrics chart: {output_path}")

if __name__ == "__main__":
    generate_architecture_diagram()
    generate_pipeline_comparison_figure()
    generate_spray_grid_visualization()
    generate_performance_metrics_chart()
    print("[✓] All report assets generated successfully!")
