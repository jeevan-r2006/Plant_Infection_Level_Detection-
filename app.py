"""
PlantCare AI – Intelligent Pesticide Sprinkling Based on Plant Infection
Complete Hybrid Computer Vision & Deep Learning Web Application.
Features:
- Robust Image Upload & Immediate High-Resolution Display (JPG, JPEG, PNG)
- Dedicated Live Webcam Capture & Retake Engine
- Pretrained MobileNetV3-Small Transfer Learning Classifier (10 Tomato PlantVillage Classes)
- Classical OpenCV Spatial Pipeline (ExG Leaf Segmentation, Dual-Range HSV Lesion Masking, Contour Bounding)
- Precision Agricultural M x N Micro-Nozzle Spraying Simulation with Interactive Play/Pause/Reset Controls
- Comprehensive Agronomic Etiology, Prevention & Verified Chemical Guidance Knowledge Base
- Modern Forest Green & Crisp White SaaS UI/UX with Live Metric Cards & Audit Downloads
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
import io
import os
import time
from datetime import datetime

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
from modules.disease_info import get_disease_info
from utils.image_utils import (
    load_and_validate_image,
    cv2_to_pil,
    pil_to_cv2,
    create_pipeline_comparison_figure,
    create_spray_animation_gif
)
from utils.report_utils import generate_csv_report, format_timestamp

# ==============================================================================
# SAMPLE SPECIMENS REGISTRY (All 10 Tomato Disease Classes)
# ==============================================================================
SAMPLE_SPECIMENS = {
    "Tomato___healthy": {
        "title": "Healthy Tomato Leaf",
        "category": "Healthy",
        "path": "sample_images/tomato___healthy.jpg",
        "desc": "Optimal vegetative health with uniform chlorophyll and zero necrotic lesions."
    },
    "Tomato___Early_blight": {
        "title": "Tomato Early Blight",
        "category": "Infected",
        "path": "sample_images/tomato___early_blight.jpg",
        "desc": "Concentric rings (target-board pattern) caused by Alternaria solani."
    },
    "Tomato___Late_blight": {
        "title": "Tomato Late Blight",
        "category": "Infected",
        "path": "sample_images/tomato___late_blight.jpg",
        "desc": "Aggressive, dark water-soaked rot caused by Phytophthora infestans."
    },
    "Tomato___Bacterial_spot": {
        "title": "Tomato Bacterial Spot",
        "category": "Infected",
        "path": "sample_images/tomato___bacterial_spot.jpg",
        "desc": "Dark punctate necrotic spots with distinct chlorotic halos (Xanthomonas)."
    },
    "Tomato___Leaf_Mold": {
        "title": "Tomato Leaf Mold",
        "category": "Infected",
        "path": "sample_images/tomato___leaf_mold.jpg",
        "desc": "Upper chlorosis with velvety olive-green down on undersides (Passalora fulva)."
    },
    "Tomato___Septoria_leaf_spot": {
        "title": "Tomato Septoria Leaf Spot",
        "category": "Infected",
        "path": "sample_images/tomato___septoria_leaf_spot.jpg",
        "desc": "Multiple small circular lesions with dark brown rims and grey centers."
    },
    "Tomato___Spider_mites_Two_spotted_spider_mite": {
        "title": "Two-Spotted Spider Mites",
        "category": "Infected",
        "path": "sample_images/tomato___spider_mites_two_spotted_spider_mite.jpg",
        "desc": "Chlorotic stippling, bronzing, and delicate silk webbing (Tetranychus urticae)."
    },
    "Tomato___Target_Spot": {
        "title": "Tomato Target Spot",
        "category": "Infected",
        "path": "sample_images/tomato___target_spot.jpg",
        "desc": "Target-like circular brown lesions with concentric rings (Corynespora cassiicola)."
    },
    "Tomato___Tomato_mosaic_virus": {
        "title": "Tomato Mosaic Virus",
        "category": "Infected",
        "path": "sample_images/tomato___tomato_mosaic_virus.jpg",
        "desc": "Alternating light/dark green mosaic mottling and leaf distortion (ToMV)."
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "title": "Tomato Yellow Leaf Curl",
        "category": "Infected",
        "path": "sample_images/tomato___tomato_yellow_leaf_curl_virus.jpg",
        "desc": "Severe upward margin curling and interveinal yellowing (TYLCV)."
    }
}

# ==============================================================================
# STREAMLIT PAGE CONFIG & MODERN AGRITECH CSS
# ==============================================================================
st.set_page_config(
    page_title="PlantCare AI | Intelligent Pesticide Sprinkling",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #F8FAF8;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        color: #1E293B;
    }
    
    /* Top Header Banner */
    .app-header {
        background: linear-gradient(135deg, #0F5132 0%, #166534 50%, #15803D 100%);
        color: #FFFFFF;
        padding: 22px 28px;
        border-radius: 14px;
        margin-bottom: 24px;
        box-shadow: 0 4px 18px rgba(15, 81, 50, 0.22);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .app-header h1 {
        color: #FFFFFF !important;
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.3px;
    }
    .app-header p {
        color: #DCFCE7 !important;
        font-size: 0.95rem;
        margin: 4px 0 0 0;
    }
    .header-badge {
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.4);
        color: #FFFFFF;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }

    /* Metric & Action Cards */
    .stat-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        height: 100%;
    }
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
    }
    .stat-title {
        font-size: 0.82rem;
        color: #64748B;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .stat-value {
        font-size: 1.95rem;
        font-weight: 700;
        color: #1E293B;
        margin: 4px 0 2px 0;
    }
    .stat-sub {
        font-size: 0.82rem;
        color: #94A3B8;
    }

    .action-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
        margin-bottom: 12px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .action-card h4 {
        margin: 0 0 6px 0;
        color: #1E293B;
        font-size: 1.05rem;
        font-weight: 600;
    }
    .action-card p {
        color: #64748B;
        font-size: 0.88rem;
        margin-bottom: 12px;
        flex-grow: 1;
    }

    /* Image Preview Container */
    .preview-container {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.05);
        margin: 16px 0;
    }
    .empty-preview-box {
        background: #F8FAFC;
        border: 2px dashed #CBD5E1;
        border-radius: 14px;
        padding: 40px 20px;
        text-align: center;
        color: #64748B;
        margin: 16px 0;
    }

    /* Meta Badges */
    .meta-badge {
        background: #F1F5F9;
        color: #334155;
        border: 1px solid #E2E8F0;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 500;
        display: inline-block;
        margin-right: 6px;
        margin-bottom: 6px;
    }

    /* Severity Badges */
    .badge-healthy {
        background-color: #ECFDF5;
        color: #065F46;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        border: 1px solid #A7F3D0;
    }
    .badge-mild {
        background-color: #FEFCE8;
        color: #854D0E;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        border: 1px solid #FEF08A;
    }
    .badge-moderate {
        background-color: #FFF7ED;
        color: #9A3412;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        border: 1px solid #FED7AA;
    }
    .badge-severe {
        background-color: #FEF2F2;
        color: #991B1B;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        border: 1px solid #FECACA;
    }

    /* Spray Simulation Badges */
    .badge-active {
        background-color: #DC2626;
        color: #FFFFFF;
        padding: 5px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
        letter-spacing: 0.5px;
    }
    .badge-paused {
        background-color: #D97706;
        color: #FFFFFF;
        padding: 5px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
        letter-spacing: 0.5px;
    }
    .badge-idle {
        background-color: #059669;
        color: #FFFFFF;
        padding: 5px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
        letter-spacing: 0.5px;
    }

    .disclaimer-box {
        background-color: #FFFBEB;
        border-left: 4px solid #F59E0B;
        padding: 12px 16px;
        border-radius: 6px;
        font-size: 0.85rem;
        color: #78350F;
        margin-top: 18px;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# LOAD DEEP LEARNING MODEL (Cached Resource)
# ==============================================================================
@st.cache_resource(show_spinner=False)
def load_cached_classifier():
    """Initializes and caches the MobileNetV3 deep learning classifier."""
    return PlantDiseaseClassifier()

classifier = load_cached_classifier()

# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================
if "history" not in st.session_state:
    st.session_state["history"] = []
if "current_analysis" not in st.session_state:
    st.session_state["current_analysis"] = None
if "active_image_record" not in st.session_state:
    st.session_state["active_image_record"] = None
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Dashboard"
if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 1
if "camera_key" not in st.session_state:
    st.session_state["camera_key"] = 1
if "simulation_status" not in st.session_state:
    st.session_state["simulation_status"] = "idle" # 'idle', 'running', 'paused'

def navigate_to(page_name: str):
    """Safely updates page navigation without losing active analysis state."""
    st.session_state["nav_page"] = page_name
    st.rerun()

# Internal default severity thresholds (Demonstration standard: 0-1.5%, 1.5-10%, 10-30%, >30%)
DEFAULT_THRESHOLDS = {
    'healthy_max': 1.5,
    'mild_max': 10.0,
    'moderate_max': 30.0
}

# ==============================================================================
# HYBRID CV + DEEP LEARNING ANALYSIS ENGINE
# ==============================================================================
def run_hybrid_analysis(bgr_input: np.ndarray, source_name: str, progress_bar=None, status_text=None) -> dict:
    """Executes the complete hybrid pipeline: CV preprocessing, leaf segmentation,
    MobileNetV3 deep learning classification, infected-region extraction, and spraying simulation."""
    if status_text:
        status_text.markdown("🔄 **Stage 1/4:** Resizing & Enhancing Local Contrast (CLAHE)...")
    if progress_bar:
        progress_bar.progress(25)

    # 1. Preprocessing (Resize, Gaussian Denoise, CLAHE)
    prep = preprocess_pipeline(bgr_input, target_size=(500, 500), filter_type="gaussian", kernel_size=5, apply_enhancement=True)

    if status_text:
        status_text.markdown("🔄 **Stage 2/4:** Isolating Plant Leaf Blade (ExG Color Index)...")
    if progress_bar:
        progress_bar.progress(50)

    # 2. Leaf Segmentation (ExG + Foliage HSV)
    leaf_mask, leaf_isolated, leaf_contours = segment_leaf_from_background(prep['original'], prep['hsv'])
    leaf_pixels = int(cv2.countNonZero(leaf_mask))
    total_pixels = 500 * 500
    has_valid_leaf = (leaf_pixels >= total_pixels * 0.04)

    if status_text:
        status_text.markdown("🔄 **Stage 3/4:** Segmenting Lesions & Running MobileNetV3 AI Inference...")
    if progress_bar:
        progress_bar.progress(75)

    # 3. Deep Learning Prediction (MobileNetV3)
    dl_res = classifier.predict(prep['original'], has_valid_leaf=has_valid_leaf, min_confidence=0.55)

    # 4. Suspected Infected Region Segmentation (Strictly restricted to leaf area)
    inf_results = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)

    # 5. Quantification & Severity Triage
    metrics = calculate_leaf_metrics(leaf_mask, inf_results['cleaned_mask'])
    
    # Overwrite health status if DL model predicts healthy with high confidence
    if dl_res['is_healthy'] and dl_res['confidence'] > 0.75:
        severity = classify_severity(0.0, DEFAULT_THRESHOLDS)
    else:
        severity = classify_severity(metrics['infection_percentage'], DEFAULT_THRESHOLDS)

    if status_text:
        status_text.markdown("🔄 **Stage 4/4:** Synthesizing Micro-Nozzle Spray Grid & Agronomic Report...")
    if progress_bar:
        progress_bar.progress(95)

    # 6. Agronomic Disease Information Retrieval
    disease_info = get_disease_info(dl_res['predicted_class'])

    # 7. Targeted Spraying Simulation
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

    # 8. Animated Mist Loop GIF
    anim_frames = generate_spray_animation_frames(spray_res['spray_overlay_bgr'], spray_res['nozzle_targets'], num_frames=6)
    gif_bytes = create_spray_animation_gif(anim_frames, duration_ms=180)

    # Thumbnail for session history
    thumb_pil = cv2_to_pil(cv2.resize(prep['rgb'], (90, 90)))

    if progress_bar:
        progress_bar.progress(100)
    if status_text:
        status_text.markdown("✅ **Analysis Complete!**")

    record = {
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
        'spray_gif': gif_bytes,
        'thumbnail': thumb_pil
    }
    return record


# ==============================================================================
# SIDEBAR NAVIGATION (Requirement 9: Exactly 4 pages)
# ==============================================================================
with st.sidebar:
    st.markdown("### 🌱 **PlantCare AI**")
    st.caption("Precision Agriculture Platform")

    pages = ["Dashboard", "Disease Detection", "Analysis Results", "Spraying Simulation"]
    if st.session_state["nav_page"] not in pages:
        st.session_state["nav_page"] = "Dashboard"

    current_idx = pages.index(st.session_state["nav_page"])
    selected_page = st.radio(
        label="Navigation Menu",
        options=pages,
        index=current_idx,
        label_visibility="collapsed"
    )

    if selected_page != st.session_state["nav_page"]:
        st.session_state["nav_page"] = selected_page
        st.rerun()

    st.markdown("---")
    
    analyzed_count = len(st.session_state["history"])
    st.caption(f"**Session History:** {analyzed_count} specimen{'s' if analyzed_count != 1 else ''}")
    
    if st.session_state["current_analysis"] is not None:
        cur_name = st.session_state["current_analysis"]["source_name"]
        st.caption(f"**Active Specimen:**\n*{cur_name[:24]}*")

    if st.button("🔄 Clear All Session Data", use_container_width=True):
        st.session_state["history"] = []
        st.session_state["current_analysis"] = None
        st.session_state["active_image_record"] = None
        st.session_state["uploader_key"] += 1
        st.session_state["camera_key"] += 1
        st.session_state["nav_page"] = "Dashboard"
        st.rerun()


# ==============================================================================
# PAGE 1: DASHBOARD (Priority 6)
# ==============================================================================
if st.session_state["nav_page"] == "Dashboard":
    st.markdown("""
    <div class="app-header">
        <div>
            <h1>🌱 PlantCare AI – Infection Detection & Targeted Spraying</h1>
            <p>Intelligent Pesticide Sprinkling Based on Plant Infection • Hybrid MobileNetV3 Deep Learning & OpenCV Precision Agriculture Platform.</p>
        </div>
        <div>
            <span class="header-badge">PRECISION AI AGTECH</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 1. Real Overview Statistics
    history = st.session_state["history"]
    total_analyzed = len(history)
    healthy_count = sum(1 for h in history if h['dl_res']['is_healthy'])
    infected_count = sum(1 for h in history if not h['dl_res']['is_healthy'] and h['has_valid_leaf'])
    avg_infection = (sum(h['metrics']['infection_percentage'] for h in history) / total_analyzed) if total_analyzed > 0 else 0.0

    scol1, scol2, scol3, scol4 = st.columns(4)
    with scol1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-title">Total Analyzed</div>
            <div class="stat-value">{total_analyzed}</div>
            <div class="stat-sub">Specimens evaluated</div>
        </div>
        """, unsafe_allow_html=True)
    with scol2:
        st.markdown(f"""
        <div class="stat-card" style="border-left: 4px solid #16A34A;">
            <div class="stat-title">Healthy Leaves</div>
            <div class="stat-value" style="color: #16A34A;">{healthy_count}</div>
            <div class="stat-sub">100% pesticide saved</div>
        </div>
        """, unsafe_allow_html=True)
    with scol3:
        st.markdown(f"""
        <div class="stat-card" style="border-left: 4px solid #DC2626;">
            <div class="stat-title">Infected Leaves</div>
            <div class="stat-value" style="color: #DC2626;">{infected_count}</div>
            <div class="stat-sub">Active foliar pathogens</div>
        </div>
        """, unsafe_allow_html=True)
    with scol4:
        st.markdown(f"""
        <div class="stat-card" style="border-left: 4px solid #2563EB;">
            <div class="stat-title">Avg Damaged Area</div>
            <div class="stat-value" style="color: #2563EB;">{avg_infection:.1f}%</div>
            <div class="stat-sub">Mean leaf blade necrosis</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Quick Actions
    st.subheader("⚡ Quick Actions")
    qcol1, qcol2, qcol3, qcol4 = st.columns(4)

    with qcol1:
        st.markdown("""
        <div class="action-card">
            <div>
                <h4>📤 Upload Plant Image</h4>
                <p>Drag and drop or browse high-resolution JPG or PNG leaf photographs.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Upload Image", key="qa_upload", use_container_width=True, type="primary"):
            st.session_state["input_mode_choice"] = "📤 Upload Image File"
            navigate_to("Disease Detection")

    with qcol2:
        st.markdown("""
        <div class="action-card">
            <div>
                <h4>📷 Live Camera</h4>
                <p>Activate your webcam to capture and analyze a real-time leaf frame.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Camera", key="qa_cam", use_container_width=True):
            st.session_state["input_mode_choice"] = "📷 Live Webcam Capture"
            navigate_to("Disease Detection")

    with qcol3:
        st.markdown("""
        <div class="action-card">
            <div>
                <h4>📊 View Results</h4>
                <p>Inspect detailed disease etiology, visible markers, and solutions.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Results", key="qa_res", use_container_width=True):
            navigate_to("Analysis Results")

    with qcol4:
        st.markdown("""
        <div class="action-card">
            <div>
                <h4>🎯 Spray Simulation</h4>
                <p>Simulate targeted boom micro-nozzle spraying and chemical savings.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Simulation", key="qa_sim", use_container_width=True):
            navigate_to("Spraying Simulation")

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Model Benchmark Performance Card
    metrics_data = get_model_evaluation_metrics()
    if metrics_data:
        st.subheader("🤖 MobileNetV3 Transfer Learning Benchmark")
        bcol1, bcol2, bcol3, bcol4 = st.columns(4)
        with bcol1:
            st.metric("Test Accuracy", f"{metrics_data.get('test_accuracy', 0)}%")
        with bcol2:
            st.metric("Macro Precision", f"{metrics_data.get('macro_precision', 0)}%")
        with bcol3:
            st.metric("Macro Recall", f"{metrics_data.get('macro_recall', 0)}%")
        with bcol4:
            st.metric("Macro F1-Score", f"{metrics_data.get('macro_f1_score', 0)}%")
        st.caption("Evaluated on independent PlantVillage test split across 10 tomato categories without data leakage.")

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Recent Analysis Log
    st.subheader("📋 Recent Analysis History")
    if total_analyzed == 0:
        st.info("No leaf analyses logged yet in this session. Click **'Upload Image'** or **'Open Camera'** above to begin.")
    else:
        for item in reversed(history[-5:]):
            badge_cls = f"badge-{item['severity']['status_class']}"
            rcol1, rcol2, rcol3, rcol4, rcol5 = st.columns([1, 3, 2, 2, 2])
            with rcol1:
                st.image(item['thumbnail'], width=70)
            with rcol2:
                st.markdown(f"**{item['source_name']}**")
                st.caption(f"{item['plant_type']}")
            with rcol3:
                st.markdown(f"**Diagnosis:** {item['dl_res']['friendly_name']}")
                st.caption(f"Confidence: {item['dl_res']['confidence_pct']}")
            with rcol4:
                st.markdown(f"<span class='{badge_cls}'>{item['severity']['level']} ({item['metrics']['infection_percentage']}%)</span>", unsafe_allow_html=True)
            with rcol5:
                if st.button("View Details", key=f"rec_dash_{item['timestamp']}"):
                    st.session_state["current_analysis"] = item
                    navigate_to("Analysis Results")
            st.divider()


# ==============================================================================
# PAGE 2: DISEASE DETECTION (Priorities 1, 2, 3 & 7)
# ==============================================================================
elif st.session_state["nav_page"] == "Disease Detection":
    st.markdown("""
    <div class="app-header">
        <div>
            <h1>🔍 Plant Disease Detection & Triage</h1>
            <p>Upload a plant leaf photo, capture from live webcam, or pick a reference specimen to run detection.</p>
        </div>
        <div>
            <span class="header-badge">STEP 1: ACQUIRE & ANALYZE</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Source Selection Switcher
    input_modes = ["📤 Upload Image File", "📷 Live Webcam Capture", "📁 Sample Leaf Library"]
    default_mode_idx = 0
    if "input_mode_choice" in st.session_state and st.session_state["input_mode_choice"] in input_modes:
        default_mode_idx = input_modes.index(st.session_state["input_mode_choice"])

    selected_mode = st.radio(
        "Choose Leaf Acquisition Method:",
        options=input_modes,
        index=default_mode_idx,
        horizontal=True
    )
    st.session_state["input_mode_choice"] = selected_mode

    st.markdown("<br>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # MODE 1: UPLOAD IMAGE FILE
    # --------------------------------------------------------------------------
    if selected_mode == "📤 Upload Image File":
        st.subheader("📤 Drag & Drop Plant Leaf Image")
        uploaded_file = st.file_uploader(
            "Upload image (Supports JPG, JPEG, PNG):",
            type=["jpg", "jpeg", "png"],
            key=f"file_uploader_{st.session_state['uploader_key']}"
        )

        if uploaded_file is not None:
            load_res = load_and_validate_image(uploaded_file, default_name=uploaded_file.name)
            if load_res['success']:
                st.session_state["active_image_record"] = load_res
            else:
                st.error(f"⚠️ **Image Loading Error:** {load_res['error']}")
                st.session_state["active_image_record"] = None

    # --------------------------------------------------------------------------
    # MODE 2: LIVE WEBCAM CAPTURE
    # --------------------------------------------------------------------------
    elif selected_mode == "📷 Live Webcam Capture":
        st.subheader("📷 Live Camera Capture")
        st.caption("Center a flat plant leaf in frame with adequate lighting, then click **'Capture Photo'**:")
        cam_snap = st.camera_input("Webcam Viewfinder:", key=f"camera_widget_{st.session_state['camera_key']}")

        if cam_snap is not None:
            load_res = load_and_validate_image(cam_snap, default_name="webcam_capture.jpg")
            if load_res['success']:
                st.session_state["active_image_record"] = load_res
            else:
                st.error(f"⚠️ **Camera Image Error:** {load_res['error']}")
                st.session_state["active_image_record"] = None

    # --------------------------------------------------------------------------
    # MODE 3: SAMPLE LEAF LIBRARY
    # --------------------------------------------------------------------------
    elif selected_mode == "📁 Sample Leaf Library":
        st.subheader("📁 PlantVillage Reference Specimens")
        sample_keys = list(SAMPLE_SPECIMENS.keys())
        sample_titles = [f"{SAMPLE_SPECIMENS[k]['title']} ({k.replace('Tomato___', '')})" for k in sample_keys]

        chosen_title = st.selectbox("Choose Reference Specimen:", sample_titles, index=0)
        chosen_key = sample_keys[sample_titles.index(chosen_title)]
        meta = SAMPLE_SPECIMENS[chosen_key]

        if os.path.exists(meta["path"]):
            load_res = load_and_validate_image(meta["path"], default_name=meta["title"])
            if load_res['success']:
                st.session_state["active_image_record"] = load_res
            st.caption(f"*{meta['desc']}*")
        else:
            st.error(f"Reference file missing at path: {meta['path']}")

    # --------------------------------------------------------------------------
    # IMMEDIATE IMAGE PREVIEW & ACTION CONTROLS (Priority 1 & 2)
    # --------------------------------------------------------------------------
    active_img = st.session_state["active_image_record"]

    if active_img is not None and active_img['success']:
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("🖼️ Selected Image Preview (Ready for Analysis)")
        
        pcol1, pcol2 = st.columns([1, 1])
        with pcol1:
            st.image(
                active_img['original_rgb'],
                caption=f"Selected Leaf: {active_img['filename']}",
                use_container_width=True
            )
        with pcol2:
            st.markdown(f"#### **Specimen Details**")
            st.markdown(f"""
            <div>
                <span class="meta-badge">📁 File: {active_img['filename']}</span>
                <span class="meta-badge">📐 Dimensions: {active_img['width']} × {active_img['height']} px</span>
                <span class="meta-badge">💾 Size: {active_img['filesize_kb']} KB</span>
                <span class="meta-badge">🎨 Format: {active_img['format']}</span>
            </div>
            """, unsafe_allow_html=True)
            st.info("Image decoded and validated successfully. Click **'Analyze Plant Disease'** below to execute the hybrid CV and MobileNetV3 deep learning pipeline.")

            act_col1, act_col2 = st.columns([2, 2])
            with act_col1:
                analyze_clicked = st.button("🚀 Analyze Plant Disease", type="primary", use_container_width=True)
            with act_col2:
                clear_clicked = st.button("🔄 Clear / Replace Image", use_container_width=True)

            if clear_clicked:
                st.session_state["active_image_record"] = None
                st.session_state["current_analysis"] = None
                st.session_state["uploader_key"] += 1
                st.session_state["camera_key"] += 1
                st.rerun()

            if analyze_clicked:
                prog_bar = st.progress(0)
                status_box = st.empty()
                time.sleep(0.05)
                analysis_res = run_hybrid_analysis(
                    active_img['bgr_array'],
                    active_img['filename'],
                    progress_bar=prog_bar,
                    status_text=status_box
                )
                st.session_state["current_analysis"] = analysis_res
                st.session_state["history"].append(analysis_res)
                st.success("Analysis executed successfully! See detailed pipeline results below.")
                st.rerun()

    else:
        st.markdown("""
        <div class="empty-preview-box">
            <h3 style="margin: 0; color: #475569;">No Leaf Selected</h3>
            <p style="margin: 6px 0 0 0;">Upload a plant leaf image (JPG, JPEG, PNG) or capture via webcam above to inspect.</p>
        </div>
        """, unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # DISPLAY MULTI-STAGE CV PIPELINE RESULTS (Priority 7)
    # --------------------------------------------------------------------------
    cur = st.session_state["current_analysis"]
    if cur is not None:
        st.markdown("---")
        st.subheader("🔬 Multi-Stage Computer Vision & AI Inference Pipeline")

        prep = cur['prep']
        leaf_mask = cur['leaf_mask']
        inf_res = cur['inf_results']
        dl_res = cur['dl_res']
        metrics = cur['metrics']
        severity = cur['severity']

        # Warning alerts
        if not cur['has_valid_leaf']:
            st.error("⚠️ **No Suitable Plant Leaf Detected:** The computer vision segmentation could not locate an unblocked leaf blade. Please reposition or upload a clearer leaf photo.")
        elif dl_res['status'] == 'uncertain':
            st.warning(f"⚠️ **{dl_res['warning_message']}**")

        # 5-stage side-by-side display (large enough to inspect)
        p1, p2, p3, p4, p5 = st.columns(5)
        with p1:
            st.image(prep['rgb'], caption="1. Original Leaf", use_container_width=True)
        with p2:
            st.image(cv2_to_pil(prep['enhanced']), caption="2. Preprocessed (CLAHE)", use_container_width=True)
        with p3:
            st.image(leaf_mask, caption="3. Leaf Blade Mask", use_container_width=True)
        with p4:
            st.image(inf_res['cleaned_mask'], caption="4. Suspected Infected Mask", use_container_width=True)
        with p5:
            st.image(cv2_to_pil(inf_res['highlighted_img']), caption="5. Bounded Lesions", use_container_width=True)

        # Quick summary banner
        badge_cls = f"badge-{severity['status_class']}"
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid #CBD5E1; padding: 16px 20px; border-radius: 12px; margin-top: 18px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 6px rgba(0,0,0,0.04);">
            <div>
                <strong>Diagnosis:</strong> {dl_res['friendly_name']} &nbsp;|&nbsp;
                <strong>Confidence:</strong> {dl_res['confidence_pct']} &nbsp;|&nbsp;
                <strong>Leaf Area:</strong> {metrics['total_leaf_pixels']:,} px &nbsp;|&nbsp;
                <strong>Affected:</strong> {metrics['infected_pixels']:,} px ({metrics['infection_percentage']}%)
            </div>
            <div>
                <span class="{badge_cls}">{severity['level']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        ncol1, ncol2 = st.columns(2)
        with ncol1:
            if st.button("📊 View Full Disease Diagnosis & Solutions 👉", use_container_width=True, type="primary"):
                navigate_to("Analysis Results")
        with ncol2:
            if st.button("🎯 Open Targeted Spraying Simulation 👉", use_container_width=True):
                navigate_to("Spraying Simulation")


# ==============================================================================
# PAGE 3: ANALYSIS RESULTS (Priority 7: Complete Diagnosis & Solutions)
# ==============================================================================
elif st.session_state["nav_page"] == "Analysis Results":
    st.markdown("""
    <div class="app-header">
        <div>
            <h1>📊 Comprehensive Diagnostic Report & Agronomic Solutions</h1>
            <p>Quantitative foliar metrics, pathogen etiology, symptoms, immediate actions, and verified chemical guidance.</p>
        </div>
        <div>
            <span class="header-badge">DIAGNOSIS & PROTOCOL</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cur = st.session_state["current_analysis"]
    if cur is None:
        st.warning("⚠️ No active analysis found! Please select or upload a plant leaf image in the 'Disease Detection' page.")
        if st.button("👈 Go to Disease Detection", type="primary"):
            navigate_to("Disease Detection")
    else:
        dl_res = cur['dl_res']
        d_info = cur['disease_info']
        metrics = cur['metrics']
        severity = cur['severity']
        prep = cur['prep']
        inf_res = cur['inf_results']

        # SECTION A: Quantitative Metrics
        st.subheader("📈 Quantitative Foliar Analysis")
        mcol1, mcol2, mcol3, mcol4 = st.columns(4)
        with mcol1:
            st.metric("Total Leaf Blade Area", f"{metrics['total_leaf_pixels']:,} px")
        with mcol2:
            st.metric("Infected Tissue Area", f"{metrics['infected_pixels']:,} px")
        with mcol3:
            st.metric("Infection Percentage", f"{metrics['infection_percentage']}%")
        with mcol4:
            st.metric("Severity Category", severity['level'])

        # Visual Comparison & Pie Chart
        st.markdown("---")
        vcol1, vcol2 = st.columns([1, 1])
        with vcol1:
            st.subheader("⚖️ Original vs Highlighted Lesions")
            sc1, sc2 = st.columns(2)
            with sc1:
                st.image(prep['rgb'], caption="Original Leaf", use_container_width=True)
            with sc2:
                st.image(cv2_to_pil(inf_res['highlighted_img']), caption="Highlighted Detection", use_container_width=True)
        with vcol2:
            st.subheader("🥧 Healthy vs Infected Foliage Ratio")
            fig, ax = plt.subplots(figsize=(4.5, 3.2))
            fig.patch.set_facecolor('#ffffff')
            slices = [metrics['healthy_pixels'], metrics['infected_pixels']]
            labels = [f"Healthy ({metrics['healthy_percentage']}%)", f"Infected ({metrics['infection_percentage']}%)"]
            colors = ['#16A34A', '#DC2626']
            explode = (0, 0.1 if metrics['infected_pixels'] > 0 else 0)
            ax.pie(slices, labels=labels, colors=colors, explode=explode, autopct='%1.1f%%',
                   startangle=140, textprops={'fontsize': 10, 'weight': 'bold'})
            ax.axis('equal')
            st.pyplot(fig)

        # SECTION B, C & D: Agronomic Knowledge Base
        st.markdown("---")
        st.subheader("📖 Disease Etiology & Comprehensive Agronomic Guidance")

        with st.expander("🔬 1. Disease Overview, Pathogen & Causes", expanded=True):
            st.markdown(f"**Pathogen Classification:** {d_info['pathogen_type']} (*{d_info['scientific_name']}*)")
            st.markdown(f"**Etiology & Overview:** {d_info['overview']}")
            st.markdown(f"**Primary Causes & Mode of Infection:** {d_info['causes']}")

        with st.expander("🔍 2. Characteristic Foliar Symptoms & Environmental Conditions", expanded=True):
            st.markdown(f"**Visible Symptoms in Active Image:** {d_info['visible_markers']}")
            st.markdown(f"**Plant Parts Commonly Affected:** {d_info['affected_parts']}")
            st.markdown(f"**Conducive Weather & Triggers:** {d_info['conditions']}")
            st.markdown("**Diagnostic Symptom Checklist:**")
            for sym in d_info['symptoms']:
                st.markdown(f"- {sym}")

        with st.expander("🛠️ 3. Immediate Actions & Cultural Management", expanded=True):
            st.markdown("**Immediate Containment Actions:**")
            for act in d_info['immediate_actions']:
                st.markdown(f"- {act}")
            st.markdown("**Cultural & Agronomic Field Practices:**")
            for cp in d_info['cultural_practices']:
                st.markdown(f"- {cp}")
            st.markdown("**Long-Term Prevention & Farm Hygiene:**")
            for prev in d_info['prevention_methods']:
                st.markdown(f"- {prev}")

        with st.expander("🧪 4. Biological Controls & Verified Chemical Classes", expanded=True):
            st.markdown("**Biological & Organic Interventions:**")
            for bio in d_info['biological_controls']:
                st.markdown(f"- {bio}")
            st.markdown("**Verified Chemical Fungicides / Pesticides Classes:**")
            for chem in d_info['chemical_classes']:
                st.markdown(f"- {chem}")

        st.markdown(f"<div class='disclaimer-box'>{AGRICULTURAL_DISCLAIMER}</div>", unsafe_allow_html=True)

        # Audit Report Downloads
        st.markdown("---")
        st.subheader("📥 Export Diagnostic Reports")
        dcol1, dcol2 = st.columns(2)
        with dcol1:
            comp_fig = create_pipeline_comparison_figure(
                prep['rgb'],
                prep['enhanced'],
                cur['leaf_mask'],
                inf_res['cleaned_mask'],
                inf_res['highlighted_img'],
                cur['spray_res']['spray_overlay_bgr']
            )
            fig_buf = io.BytesIO()
            comp_fig.savefig(fig_buf, format="PNG", dpi=200, bbox_inches='tight')
            st.download_button(
                label="⬇️ Download 6-Panel Diagnostic Sheet (PNG)",
                data=fig_buf.getvalue(),
                file_name=f"pipeline_sheet_{cur['source_name']}.png",
                mime="image/png",
                use_container_width=True
            )
        with dcol2:
            csv_payload = {
                'timestamp': cur['timestamp'],
                'source_name': cur['source_name'],
                'total_leaf_pixels': metrics['total_leaf_pixels'],
                'infected_pixels': metrics['infected_pixels'],
                'healthy_pixels': metrics['healthy_pixels'],
                'infection_percentage': metrics['infection_percentage'],
                'healthy_percentage': metrics['healthy_percentage'],
                'num_patches': inf_res['num_patches'],
                'severity_level': severity['level'],
                'action_summary': severity['action_summary'],
                'spray_required': severity['spray_required'],
                'active_nozzles': cur['grid_res']['active_nozzles'],
                'inactive_nozzles': cur['grid_res']['inactive_leaf_nozzles'],
                'chemical_saved_pct': cur['grid_res']['chemical_saved_pct'],
                'recommendation': f"{dl_res['friendly_name']}: {severity['recommendation']}"
            }
            csv_string = generate_csv_report(csv_payload)
            st.download_button(
                label="⬇️ Download Agronomic CSV Audit Report",
                data=csv_string,
                file_name=f"diagnosis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )


# ==============================================================================
# PAGE 4: SPRAYING SIMULATION (Priority 8: Interactive Spray Simulation)
# ==============================================================================
elif st.session_state["nav_page"] == "Spraying Simulation":
    st.markdown("""
    <div class="app-header">
        <div>
            <h1>🎯 Intelligent Targeted Pesticide Sprinkling Simulation</h1>
            <p>Precise micro-nozzle actuation model directed strictly by the OpenCV infected-region segmentation mask.</p>
        </div>
        <div>
            <span class="header-badge">PRECISION SPRAYING ENGINE</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cur = st.session_state["current_analysis"]
    if cur is None:
        st.warning("⚠️ No active analysis found! Please select or upload a plant leaf image in the 'Disease Detection' page.")
        if st.button("👈 Go to Disease Detection", type="primary"):
            navigate_to("Disease Detection")
    else:
        dl_res = cur['dl_res']
        metrics = cur['metrics']
        severity = cur['severity']
        spray_res = cur['spray_res']
        grid_res = cur['grid_res']
        inf_res = cur['inf_results']
        prep = cur['prep']

        # Interactive Simulation Controls
        st.subheader("🎮 Simulation Control Panel")
        ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4 = st.columns([2, 2, 2, 3])

        with ctrl_col1:
            if st.button("▶️ Start Simulation", use_container_width=True, type="primary"):
                st.session_state["simulation_status"] = "running"
                st.rerun()

        with ctrl_col2:
            if st.button("⏸️ Pause Simulation", use_container_width=True):
                st.session_state["simulation_status"] = "paused"
                st.rerun()

        with ctrl_col3:
            if st.button("🔄 Reset Simulation", use_container_width=True):
                st.session_state["simulation_status"] = "idle"
                st.rerun()

        with ctrl_col4:
            status = st.session_state["simulation_status"]
            if status == "running":
                st.markdown("<span class='badge-active'>● SIMULATION ACTIVE (SPRAYING ON)</span>", unsafe_allow_html=True)
            elif status == "paused":
                st.markdown("<span class='badge-paused'>❚❚ SIMULATION PAUSED</span>", unsafe_allow_html=True)
            else:
                st.markdown("<span class='badge-idle'>○ STANDBY (TARGET PLAN READY)</span>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Efficiency Metric Cards
        ecol1, ecol2, ecol3, ecol4 = st.columns(4)
        with ecol1:
            st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #16A34A;">
                <div class="stat-title">Pesticide Waste Saved</div>
                <div class="stat-value" style="color: #16A34A;">{grid_res['chemical_saved_pct']}%</div>
                <div class="stat-sub">vs Blanket full-canopy spraying</div>
            </div>
            """, unsafe_allow_html=True)
        with ecol2:
            st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #DC2626;">
                <div class="stat-title">Active Targeted Nozzles</div>
                <div class="stat-value" style="color: #DC2626;">{grid_res['active_nozzles']} ON</div>
                <div class="stat-sub">Firing exclusively at infected spots</div>
            </div>
            """, unsafe_allow_html=True)
        with ecol3:
            st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #2563EB;">
                <div class="stat-title">Protected Healthy Sectors</div>
                <div class="stat-value" style="color: #2563EB;">{grid_res['inactive_leaf_nozzles']} OFF</div>
                <div class="stat-sub">Valves closed (zero chemical waste)</div>
            </div>
            """, unsafe_allow_html=True)
        with ecol4:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-title">Sprayer Strategy</div>
                <div style="font-size: 1.15rem; font-weight: 700; color: #1E293B; margin-top: 6px;">{severity['pesticide_mode']}</div>
                <div class="stat-sub">{severity['action_summary']}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Visual Simulation
        st.subheader("💧 Visual Targeted Spraying Display")
        st.caption("🟢 Green: Protected healthy foliage | 🔴 Red: Infected region | 🟡 Rings: Micro-nozzle targeting cones")

        vcol1, vcol2 = st.columns(2)
        with vcol1:
            st.markdown("##### 1. Dynamic Aerosol Mist Deposition")
            sim_state = st.session_state["simulation_status"]
            if sim_state == "running" and cur['spray_gif']:
                st.image(cur['spray_gif'], caption="Targeted micro-droplets pulsing strictly over infected centroids", use_container_width=True)
            elif sim_state == "paused":
                st.image(cv2_to_pil(spray_res['spray_overlay_bgr']), caption="Targeted Spray Map (Paused)", use_container_width=True)
            else:
                st.image(cv2_to_pil(spray_res['spray_overlay_bgr']), caption="Targeted Spray Map (Click Start Simulation to activate)", use_container_width=True)

        with vcol2:
            st.markdown("##### 2. OpenCV Infection Mask Strictly Driving Spraying")
            st.image(inf_res['cleaned_mask'], caption="Binary mask strictly directing nozzle valve triggers (no spraying on healthy tissue)", use_container_width=True)

        st.markdown("---")

        # 8x8 Nozzle Boom Matrix & Comparison Table
        gcol1, gcol2 = st.columns([1, 1])
        with gcol1:
            st.subheader("🚜 Agricultural Boom Matrix (8×8 Grid)")
            st.caption("Micro-solenoid valve status across an 8x8 boom sprayer.")
            
            grid = grid_res['grid_status']
            fig_grid, ax_grid = plt.subplots(figsize=(5, 5))
            fig_grid.patch.set_facecolor('#ffffff')
            
            cmap_custom = plt.matplotlib.colors.ListedColormap(['#F1F5F9', '#BBF7D0', '#EF4444'])
            bounds = [-1.5, -0.5, 0.5, 1.5]
            norm = plt.matplotlib.colors.BoundaryNorm(bounds, cmap_custom.N)
            
            ax_grid.imshow(grid, cmap=cmap_custom, norm=norm)
            ax_grid.set_xticks(range(8))
            ax_grid.set_yticks(range(8))
            ax_grid.set_xticklabels([f"C{c+1}" for c in range(8)], fontsize=8)
            ax_grid.set_yticklabels([f"R{r+1}" for r in range(8)], fontsize=8)
            ax_grid.grid(color='#E2E8F0', linestyle='-', linewidth=0.8)

            for r in range(8):
                for c in range(8):
                    val = grid[r, c]
                    txt = "ON" if val == 1 else ("OFF" if val == 0 else "")
                    color = "white" if val == 1 else ("#166534" if val == 0 else "#94A3B8")
                    ax_grid.text(c, r, txt, ha='center', va='center', color=color, fontsize=8, weight='bold')

            st.pyplot(fig_grid)

        with gcol2:
            st.subheader("⚖️ Blanket vs Precision Spraying")
            st.markdown("""
            | Parameter | Blanket Spraying | Precision Sprinkling | Advantage |
            | :--- | :--- | :--- | :--- |
            | **Coverage Area** | 100% of leaf surface | Only infected patches | **Up to 85%+ chemical savings** |
            | **Healthy Foliage** | Drenched in chemicals | Maintained chemical-free | **Zero chemical phytotoxicity** |
            | **Soil Runoff** | High toxic runoff | Negligible runoff | **Eco-friendly groundwater** |
            | **Operating Cost** | High recurring cost | Drastically reduced | **Cost-efficient farming** |
            | **Targeting** | Indiscriminate | Computer vision guided | **Maximum pathogen control** |
            """)

            st.success(f"🌱 **Chemical Reduction:** This precision model saves **{grid_res['chemical_saved_pct']}%** of chemical volume on this leaf specimen!")

        st.markdown(f"<div class='disclaimer-box'>{AGRICULTURAL_DISCLAIMER}</div>", unsafe_allow_html=True)
