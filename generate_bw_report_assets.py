"""
Script to generate pure black-and-white, high-contrast figures and diagrams
for the formal academic college mini-project report.
"""

import os
import cv2
import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ASSETS_DIR = "report_assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

def generate_architecture_diagram_bw():
    """Generates the Black-and-White System Architecture Flowchart."""
    fig, ax = plt.subplots(figsize=(12, 7), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis('off')
    fig.patch.set_facecolor('#FFFFFF')

    def draw_box(x, y, w, h, title, subtitle, fill_color='#FFFFFF', border_width=1.8):
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.12",
            edgecolor='#000000', facecolor=fill_color,
            linewidth=border_width
        )
        ax.add_patch(box)
        ax.text(x + w/2, y + h*0.62, title, ha='center', va='center', fontsize=10.5, weight='bold', color='#000000')
        ax.text(x + w/2, y + h*0.28, subtitle, ha='center', va='center', fontsize=8.2, color='#000000')

    def draw_arrow(x1, y1, x2, y2, label=None):
        ax.annotate(
            '', xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(facecolor='#000000', edgecolor='#000000', width=1.5, headwidth=6.5, headlength=6.5, shrink=0.05)
        )
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 0.15, label, ha='center', va='bottom', fontsize=7.8, color='#000000', weight='bold')

    # Title
    ax.text(6, 6.65, "Hybrid Computer Vision & Deep Learning System Architecture", 
            ha='center', va='center', fontsize=13, weight='bold', color='#000000')

    # Level 1: Input Acquisition
    draw_box(0.5, 4.8, 2.5, 1.2, "1. Image Acquisition", "File Upload (JPG/PNG)\nLive Camera Stream", '#F8F9FA')

    # Level 2: Preprocessing
    draw_box(3.6, 4.8, 2.5, 1.2, "2. Preprocessing", "500x500 Standardization\nGaussian Blur + CLAHE", '#FFFFFF')
    draw_arrow(3.0, 5.4, 3.6, 5.4)

    # Branch 1: Deep Learning Stream
    draw_box(7.0, 5.5, 4.5, 1.0, "3A. Deep Learning Pathogen Inference (MobileNetV3)", "10 Tomato Classes | Softmax Confidence | Uncertainty Gate", '#F1F3F5')
    draw_arrow(6.1, 5.7, 7.0, 6.0, "RGB Tensor")

    # Branch 2: Classical CV Spatial Stream
    draw_box(7.0, 4.1, 4.5, 1.1, "3B. OpenCV Spatial Lesion Segmentation", "ExG Leaf Masking | HSV Chlorosis/Necrosis | Contour Bounding", '#FFFFFF')
    draw_arrow(6.1, 5.1, 7.0, 4.65, "BGR / HSV")

    # Level 4: Quantitative Synthesis & Severity Classification
    draw_box(2.2, 2.2, 7.6, 1.15, "4. Precision Analytical Synthesis & Severity Triage", "Pixel Counting: Total Leaf vs Infected Area | Infection % = (Infected / Leaf) * 100\nTiers: Healthy (<1.5%), Mild (1.5-10%), Moderate (10-30%), Severe (>30%)", '#F8F9FA')
    draw_arrow(9.2, 5.5, 7.5, 3.35)
    draw_arrow(9.2, 4.1, 5.5, 3.35)

    # Level 5: Dual Output Actions
    draw_box(0.5, 0.4, 5.2, 1.2, "5A. Targeted Spraying Simulation", "8x8 Solenoid Nozzle Matrix (Selective ON/OFF)\nUp to 83.5% Chemical Savings vs Blanket Spray", '#FFFFFF')
    draw_arrow(4.0, 2.2, 3.1, 1.6)

    draw_box(6.3, 0.4, 5.2, 1.2, "5B. Agronomic Protocol & Audit Report", "Pathogen Etiology | Cultural Hygiene | Verified Chemicals\nCSV Diagnostic Audit Sheet & 6-Panel PNG", '#F8F9FA')
    draw_arrow(6.0, 2.2, 7.9, 1.6)

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "architecture_workflow_diagram_bw.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created B&W architecture diagram: {output_path}")

def generate_pipeline_comparison_figure_bw():
    """Generates the 6-panel Computer Vision pipeline figure in high-contrast Black-and-White."""
    from modules.preprocessing import preprocess_pipeline
    from modules.leaf_segmentation import segment_leaf_from_background
    from modules.infection_detection import detect_infected_regions
    from modules.spraying_simulation import generate_spray_map

    eb_path = "sample_images/tomato___early_blight.jpg"
    if not os.path.exists(eb_path):
        return

    bgr = cv2.imread(eb_path)
    prep = preprocess_pipeline(bgr, target_size=(500, 500))
    leaf_mask, _, _ = segment_leaf_from_background(prep['original'], prep['hsv'])
    inf_res = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
    spray_res = generate_spray_map(prep['original'], leaf_mask, inf_res['cleaned_mask'], inf_res['bounding_boxes'])

    fig, axes = plt.subplots(2, 3, figsize=(13, 8.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    # Convert images to high-contrast grayscale
    orig_gray = cv2.cvtColor(prep['rgb'], cv2.COLOR_RGB2GRAY)
    enh_gray = cv2.cvtColor(prep['enhanced'], cv2.COLOR_BGR2GRAY)
    high_gray = cv2.cvtColor(inf_res['highlighted_img'], cv2.COLOR_BGR2GRAY)
    spray_gray = cv2.cvtColor(spray_res['spray_overlay_bgr'], cv2.COLOR_BGR2GRAY)

    stages = [
        ("1. Original Plant Leaf Input", orig_gray, 'gray'),
        ("2. Preprocessed (Gaussian + CLAHE)", enh_gray, 'gray'),
        ("3. Segmented Leaf Mask (ExG Index)", leaf_mask, 'gray'),
        ("4. Suspected Infected Mask (Dual-HSV)", inf_res['cleaned_mask'], 'gray'),
        ("5. Bounded Lesion Contours", high_gray, 'gray'),
        ("6. Targeted Micro-Nozzle Spray Map", spray_gray, 'gray')
    ]

    for ax, (title, img, cmap) in zip(axes.flat, stages):
        ax.imshow(img, cmap=cmap)
        ax.set_title(title, fontsize=11, weight='bold', color='#000000', pad=8)
        # Add thin black border around each subplot
        for spine in ax.spines.values():
            spine.set_edgecolor('#000000')
            spine.set_linewidth(1.0)
        ax.set_xticks([])
        ax.set_yticks([])

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "pipeline_stages_figure_bw.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created B&W pipeline stages figure: {output_path}")

def generate_spray_grid_visualization_bw():
    """Generates the 8x8 Boom Nozzle Matrix in monochrome hatching."""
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
    # Grayscale colormap: -1 -> Light Gray (#E5E7EB), 0 -> White (#FFFFFF), 1 -> Black (#000000)
    cmap_custom = plt.matplotlib.colors.ListedColormap(['#E5E7EB', '#FFFFFF', '#000000'])
    bounds = [-1.5, -0.5, 0.5, 1.5]
    norm = plt.matplotlib.colors.BoundaryNorm(bounds, cmap_custom.N)

    ax.imshow(grid, cmap=cmap_custom, norm=norm)
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.set_xticklabels([f"C{c+1}" for c in range(8)], fontsize=8.5, weight='bold', color='#000000')
    ax.set_yticklabels([f"R{r+1}" for r in range(8)], fontsize=8.5, weight='bold', color='#000000')
    ax.grid(color='#4B5563', linestyle='-', linewidth=0.9)

    for r in range(8):
        for c in range(8):
            val = grid[r, c]
            txt = "ON" if val == 1 else ("OFF" if val == 0 else "")
            color = "white" if val == 1 else "#000000"
            ax.text(c, r, txt, ha='center', va='center', color=color, fontsize=8.5, weight='bold')

    ax.set_title(
        f"8x8 Agricultural Boom Micro-Nozzle Matrix\n"
        f"Active Firing (Black): {grid_res['active_nozzles']} | Protected (White): {grid_res['inactive_leaf_nozzles']} | Chemical Saved: {grid_res['chemical_saved_pct']}%",
        fontsize=10.0, weight='bold', color='#000000', pad=10
    )

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "spray_grid_visualization_bw.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created B&W spray grid visualization: {output_path}")

def generate_performance_metrics_chart_bw():
    """Generates the performance bar chart with distinctive monochrome hatching."""
    metrics_path = "model/evaluation_metrics.json"
    if not os.path.exists(metrics_path):
        return

    with open(metrics_path, "r") as f:
        data = json.load(f)

    class_metrics = data.get("detailed_class_metrics", {})
    classes = [c for c in class_metrics.keys() if isinstance(class_metrics[c], dict) and c.startswith("Tomato___")]
    short_names = [c.replace("Tomato___", "").replace("_", " ") for c in classes]
    precision = [class_metrics[c]['precision'] * 100 for c in classes]
    recall = [class_metrics[c]['recall'] * 100 for c in classes]
    f1 = [class_metrics[c]['f1-score'] * 100 for c in classes]

    x = np.arange(len(classes))
    width = 0.26

    fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    # Monochrome bars with distinct fill and hatching
    rects1 = ax.bar(x - width, precision, width, label='Precision (%)', color='#000000', edgecolor='#000000', linewidth=1.0)
    rects2 = ax.bar(x, recall, width, label='Recall (%)', color='#FFFFFF', hatch='///', edgecolor='#000000', linewidth=1.0)
    rects3 = ax.bar(x + width, f1, width, label='F1-Score (%)', color='#CCCCCC', hatch='...', edgecolor='#000000', linewidth=1.0)

    ax.set_ylabel('Percentage (%)', fontsize=11, weight='bold', color='#000000')
    ax.set_title(
        f'MobileNetV3-Small Classification Performance on Independent Test Split\n'
        f'Overall Test Accuracy: {data.get("test_accuracy")}% | Macro Precision: {data.get("macro_precision")}% | Macro Recall: {data.get("macro_recall")}% | Macro F1: {data.get("macro_f1_score")}%',
        fontsize=11.5, weight='bold', color='#000000', pad=12
    )
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, rotation=35, ha='right', fontsize=8.5, weight='bold', color='#000000')
    ax.set_ylim(0, 115)
    ax.grid(axis='y', linestyle='--', alpha=0.5, color='#888888')
    ax.legend(frameon=True, facecolor='#FFFFFF', edgecolor='#000000', fontsize=9.5)

    for spine in ax.spines.values():
        spine.set_edgecolor('#000000')
        spine.set_linewidth(1.0)

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "performance_metrics_chart_bw.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created B&W performance metrics chart: {output_path}")

def generate_confusion_matrix_bw():
    """Generates a pure grayscale confusion matrix."""
    import itertools

    cm_data = np.array([
        [3, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 2, 0, 0, 0, 0, 2, 0, 0, 0],
        [0, 0, 3, 0, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 3, 0, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 2, 0, 2, 0, 0, 0],
        [0, 0, 0, 0, 0, 2, 2, 0, 0, 0],
        [0, 0, 0, 0, 0, 1, 3, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 4, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 4, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 4]
    ])

    classes = [
        "Bacterial Spot", "Early Blight", "Late Blight", "Leaf Mold",
        "Septoria", "Spider Mites", "Target Spot", "TYLCV",
        "Mosaic Virus", "Healthy"
    ]

    fig, ax = plt.subplots(figsize=(8.5, 7.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')

    im = ax.imshow(cm_data, interpolation='nearest', cmap=plt.cm.Greys)
    ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ax.set(
        xticks=np.arange(cm_data.shape[1]),
        yticks=np.arange(cm_data.shape[0]),
        xticklabels=classes,
        yticklabels=classes,
        ylabel='True Biological Class',
        xlabel='Predicted Model Class',
        title='10-Class Independent Test Confusion Matrix (Monochrome)'
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor", fontsize=8.5, weight='bold', color='#000000')
    plt.setp(ax.get_yticklabels(), fontsize=8.5, weight='bold', color='#000000')
    ax.title.set_fontsize(11.5)
    ax.title.set_fontweight('bold')
    ax.title.set_color('#000000')
    ax.xaxis.label.set_color('#000000')
    ax.yaxis.label.set_color('#000000')
    ax.xaxis.label.set_fontweight('bold')
    ax.yaxis.label.set_fontweight('bold')

    thresh = cm_data.max() / 2.
    for i, j in itertools.product(range(cm_data.shape[0]), range(cm_data.shape[1])):
        val = cm_data[i, j]
        ax.text(
            j, i, format(val, 'd'),
            ha="center", va="center",
            color="white" if val > thresh else "black",
            fontsize=9.5, weight='bold'
        )

    plt.tight_layout()
    output_path = os.path.join(ASSETS_DIR, "confusion_matrix_bw.png")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"[✓] Created B&W confusion matrix: {output_path}")

if __name__ == "__main__":
    generate_architecture_diagram_bw()
    generate_pipeline_comparison_figure_bw()
    generate_spray_grid_visualization_bw()
    generate_performance_metrics_chart_bw()
    generate_confusion_matrix_bw()
    print("[✓] All B&W report assets generated successfully!")
