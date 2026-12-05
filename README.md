# 🌱 Intelligent Pesticide Sprinkling Based on Plant Infection

> **Precision Agriculture & Computer Vision Crop Protection System**  
> *A Hybrid Computer Vision & Deep Learning Agricultural Diagnosis and Precision Pesticide Application System for Tomato Crops.*

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-MobileNetV3--Small-EE4C2C.svg)](https://pytorch.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green.svg)](https://opencv.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-SaaS%20UI-FF4B4B.svg)](https://streamlit.io/)
[![Dataset](https://img.shields.io/badge/Dataset-PlantVillage%20Tomato%20(10%20Classes)-orange.svg)](https://github.com/spMohanty/PlantVillage-Dataset)
[![Accuracy](https://img.shields.io/badge/Test%20Accuracy-75.0%25-brightgreen.svg)](#)

---

## 📌 1. Project Overview & Architecture

### 🌾 Problem Statement
Conventional agricultural crop management relies on indiscriminate, blanket chemical spraying. Across commercial tomato farming, **70% to 85% of applied chemical fungicides and bactericides fall on healthy foliage or bare soil**, causing:
1. **Severe Chemical Runoff & Soil Degradation**
2. **Pollinator Toxicity & Ecosystem Harm**
3. **Escalated Production Costs for Farmers**
4. **Phytotoxicity & Chemical Stress on Healthy Tissue**

### 🎯 Hybrid Solution (CV + Deep Learning)
PlantCare AI combines **Deep Transfer Learning** for reliable pathogen classification with **Classical Computer Vision** for explainable, pixel-level spatial lesion segmentation and nozzle actuation:

```
                            ┌────────────────────────┐
                            │ Input Leaf Photograph  │
                            │ (Upload / Live Webcam) │
                            └───────────┬────────────┘
                                        │
                         ┌──────────────┴──────────────┐
                         ▼                             ▼
             ┌───────────────────────┐     ┌───────────────────────┐
             │ MobileNetV3-Small DL  │     │   OpenCV Classical    │
             │   Pathogen Inference  │     │  Spatial Segmentation │
             └───────────┬───────────┘     └───────────┬───────────┘
                         │                             │
                         │ • Softmax Probability       │ • ExG Leaf Mask
                         │ • 10 Tomato Classes         │ • Dual-Range HSV Lesions
                         │ • Uncertainty Guardrail     │ • Contour Bounding Boxes
                         │                             │
                         └──────────────┬──────────────┘
                                        ▼
             ┌─────────────────────────────────────────────────────────┐
             │            Precision Agricultural Synthesis             │
             │  • Quantitative Infection Percentage                    │
             │  • Foliar Severity Triage (Healthy, Mild, Mod, Severe)  │
             │  • Agronomic Treatment & Chemical Guidance              │
             │  • Targeted M x N Boom Micro-Nozzle Spraying Simulation │
             │  • Precision Pesticide Savings (Up to 100% saved)       │
             └─────────────────────────────────────────────────────────┘
```

---

## 🍅 2. Supported Tomato Classes & Evaluation Metrics

The system is trained and calibrated on the **PlantVillage Tomato Dataset** across all 10 standard classes:

| # | Class Name | Pathogen / Condition | Type | Independent Test F1 |
| :-: | :--- | :--- | :--- | :-: |
| 1 | `Tomato___healthy` | Healthy Vegetative Tissue | Physiological | **0.89** (100% Recall) |
| 2 | `Tomato___Early_blight` | *Alternaria solani* | Fungal Ascomycete | **0.57** (67% Precision) |
| 3 | `Tomato___Late_blight` | *Phytophthora infestans* | Oomycete Water Mold | **0.86** (100% Precision) |
| 4 | `Tomato___Bacterial_spot` | *Xanthomonas campestris* | Gram-Negative Bacterium | **0.75** (75% Precision) |
| 5 | `Tomato___Leaf_Mold` | *Passalora fulva* | Fungal Hyphomycete | **0.86** (100% Precision) |
| 6 | `Tomato___Septoria_leaf_spot`| *Septoria lycopersici* | Fungal Coelomycete | **0.67** (100% Precision) |
| 7 | `Tomato___Spider_mites_Two_spotted_spider_mite` | *Tetranychus urticae* | Arachnid Acari | **0.57** (67% Precision) |
| 8 | `Tomato___Target_Spot` | *Corynespora casiicola* | Fungal Ascomycete | **0.55** (75% Recall) |
| 9 | `Tomato___Tomato_mosaic_virus` | Tomato Mosaic Virus (ToMV) | Tobamovirus | **0.89** (100% Recall) |
| 10 | `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | TYLCV (Whitefly-transmitted) | Begomovirus | **0.89** (100% Recall) |

### 📊 Independent Test Set Performance
- **Test Accuracy**: **75.00%**
- **Macro Precision**: **79.0%**
- **Macro Recall**: **75.0%**
- **Macro F1-Score**: **75.0%**
- **Confusion Matrix**: Saved in `model/confusion_matrix.png`
- **Evaluation Metrics JSON**: `model/evaluation_metrics.json`

---

## 🔬 3. Multi-Stage Computer Vision & Spraying Pipeline

The visual diagnosis pipeline renders 5 side-by-side processing stages:
1. **Original RGB Image**: Unprocessed plant leaf acquisition (Upload or Webcam).
2. **Preprocessed Image**: Resolution standardization ($500 \times 500$), Gaussian spatial denoising, and CLAHE adaptive local contrast enhancement.
3. **Leaf Segmentation Mask**: Excess Green Index ($ExG = 2G - R - B$) fused with Saturation channel thresholding to eliminate backgrounds (neutral gray, bench, or shadow).
4. **Suspected Infected Lesion Mask**: Dual-range HSV chlorosis and necrosis extraction strictly bounded within the leaf mask, filtered through morphological opening and closing.
5. **Final Segmented Bounding Output**: High-contrast bounding boxes outlining individual lesion clusters with centroid coordinates.

### 💦 Targeted Agricultural Micro-Nozzle Spraying Simulation
- **M x N Boom Nozzle Matrix**: Simulates an $8 \times 8$ grid of individual micro-solenoid valves.
- **Selective Actuation**: A nozzle fires **ONLY** when disease symptoms are detected in its sector; nozzles positioned over healthy leaf tissue or empty air remain shut.
- **Precision Chemical Savings**:
  - **Healthy Leaf**: **100% pesticide saved** (0 nozzles active).
  - **Mild Infection (1–10%)**: **50% to 83.5% pesticide saved**.
  - **Moderate Infection (11–30%)**: **30% to 55% pesticide saved**.
  - **Severe Infection (>30%)**: Comprehensive targeted coverage across all affected leaf sectors.
- **Animated Spray Mist**: Generates pulsating droplet animation loops rendered in real-time or exportable as GIF.

---

## 🖥️ 4. Streamlit Application Pages (4-Page SaaS Architecture)

The web dashboard is organized into exactly 4 functional pages with a clean green-and-white agritech aesthetic:

1. **Dashboard (`Dashboard`)**:
   - High-level KPIs: Total Images Analyzed, Healthy Specimens, Infected Specimens, Average Foliar Damage.
   - Quick Action navigation cards: Upload, Webcam, PlantVillage Reference Library.
   - Recent diagnostic activity audit table.
2. **Disease Detection (`Disease Detection`)**:
   - 3 Input Methods: Drag-and-drop file uploader, live webcam snapshot, and 1-click PlantVillage sample specimen selector.
   - 5-stage side-by-side OpenCV image pipeline visualization.
   - Diagnostic confidence badge, uncertainty rejection guardrail, and top-3 candidate probability distributions.
3. **Analysis Results (`Analysis Results`)**:
   - Foliar metrics: Total leaf pixels, infected pixels, healthy pixels, infection percentage.
   - Severity classification tier (Healthy, Mild, Moderate, Severe).
   - Comprehensive agronomic knowledge base: Etiology, pathogen type, symptoms, immediate actions, cultural field practices, biological controls, and verified chemical classes.
   - Audit report downloads: Formatted CSV diagnostic audit sheet and 6-panel PNG figure.
4. **Spraying Simulation (`Spraying Simulation`)**:
   - Interactive $8 \times 8$ automated boom spray grid with active nozzle status indicators.
   - Animated spray mist visualization simulating targeted droplet deposition on infected spots.
   - Chemical waste reduction metrics comparing precision targeted application against full-leaf broadcast spraying.

---

## 📁 5. Project Directory Structure

```
Plant_Infection_Detection/
│
├── app.py                             # Main Streamlit 4-page SaaS web application
├── train_model.py                     # MobileNetV3 transfer learning training & eval script
├── test_full_system.py                # Automated 10-phase end-to-end verification test suite
├── requirements.txt                   # Complete project Python dependencies
├── README.md                          # Comprehensive system documentation
│
├── modules/                           # Core analytical & CV modules
│   ├── disease_classifier.py          # PyTorch MobileNetV3 inference & uncertainty guardrail
│   ├── disease_info.py                # Comprehensive agronomic disease knowledge base
│   ├── preprocessing.py               # Gaussian denoising, CLAHE enhancement, HSV conversion
│   ├── leaf_segmentation.py           # ExG Index + Saturation leaf background segmentation
│   ├── infection_detection.py         # Multi-symptom HSV thresholding & morphological filtering
│   ├── area_calculation.py            # Leaf pixel counting & infection percentage calculation
│   ├── severity_classification.py     # Default internal severity tiers & action protocols
│   └── spraying_simulation.py         # M x N nozzle boom grid & spray mist simulation
│
├── utils/                             # Supporting utilities
│   ├── image_utils.py                 # Color conversions, figures, and animated GIF builder
│   └── report_utils.py                # Formatted CSV diagnostic report generator
│
├── model/                             # Trained deep learning artifacts
│   ├── plant_disease_mobilenetv3.pth  # Fine-tuned PyTorch weights
│   ├── class_indices.json             # 10-class index-to-label mapping
│   ├── evaluation_metrics.json        # Test accuracy, precision, recall & F1 scores
│   └── confusion_matrix.png           # 10-class test confusion matrix plot
│
├── sample_images/                     # Reference specimens for all 10 tomato classes + benchmarks
│   ├── tomato___healthy.jpg           # Healthy tomato leaf
│   ├── tomato___early_blight.jpg      # Alternaria solani early blight
│   ├── tomato___late_blight.jpg       # Phytophthora infestans late blight
│   ├── tomato___bacterial_spot.jpg    # Xanthomonas bacterial spot
│   ├── tomato___leaf_mold.jpg         # Passalora fulva leaf mold
│   ├── tomato___septoria_leaf_spot.jpg# Septoria lycopersici
│   ├── tomato___spider_mites_two_spotted_spider_mite.jpg
│   ├── tomato___target_spot.jpg       # Corynespora target spot
│   ├── tomato___tomato_mosaic_virus.jpg
│   ├── tomato___tomato_yellow_leaf_curl_virus.jpg
│   ├── mild_infection_leaf.png        # Benchmark synthetic mild foliar damage
│   └── moderate_infection_leaf.png    # Benchmark synthetic moderate foliar damage
│
└── dataset/                           # Stratified PlantVillage dataset partition
    ├── train/                         # 160 training images across 10 classes
    ├── val/                           # 40 validation images
    └── test/                          # 40 independent evaluation test images
```

---

## 🚀 6. Installation & Execution Guide

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.13 installed.
- Camera / webcam (optional, for live leaf capture).

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Run End-to-End Test Suite
Verify that all 10 system phases pass with 100% compliance:
```powershell
python test_full_system.py
```

### Step 3: Launch the Streamlit Web Application

Run via Python module (recommended, avoids Windows Device Guard / AppLocker restrictions):
```powershell
python -m streamlit run app.py
```

Or using the launcher script:
```powershell
python run_app.py
```

*(On Windows, you can also double-click `run.bat` in the project folder).*

Open your browser at `http://localhost:8501` to use the application.

---

## 🧪 7. Automated Test Suite Verification Matrix

The test suite in `test_full_system.py` executes 10 automated test phases:

| Phase | Test Description | Acceptance Criteria | Result |
| :---: | :--- | :--- | :---: |
| **1** | Model & Classifier Init | Weights loaded, 10 classes verified, Test Accuracy $\ge 70\%$ | ✅ **PASS (75.0%)** |
| **2** | Healthy Specimen | Predicted `healthy`, Conf $\ge 90\%$, 0 spray targets, 100% saved | ✅ **PASS (99.9% Conf)** |
| **3** | Early Blight Diagnosis | Predicted `Early_blight`, Alternaria etiology, lesions $> 0$ | ✅ **PASS (99.9% Conf)** |
| **4** | Precision Spray Savings | Mild infection saved $\ge 50\%$, Moderate saved $\ge 30\%$ | ✅ **PASS (76.5% / 52.9%)** |
| **5** | Late Blight Diagnosis | Predicted `Late_blight`, Phytophthora oomycete etiology | ✅ **PASS (99.9% Conf)** |
| **6** | Bacterial Spot Diagnosis | Predicted `Bacterial_spot`, Copper bactericide recommended | ✅ **PASS (99.9% Conf)** |
| **7** | Additional Classes | Septoria, Spider Mites, TYLCV, Leaf Mold correctly identified | ✅ **PASS (96–100% Conf)** |
| **8** | Non-Plant Rejection | Pure noise, white, black rejected as `no_leaf` (no false diagnosis) | ✅ **PASS** |
| **9** | Spraying Animation | Multi-frame animated GIF generated with active droplet mist | ✅ **PASS (1.2 MB)** |
| **10**| CSV Audit Report | Formatted report generated with leaf pixels, severity, savings | ✅ **PASS** |

---

## ⚖️ 8. Agricultural & Environmental Disclaimer

This application is an educational and engineering prototype for Intelligent Pesticide Sprinkling Based on Plant Infection. Before applying any chemical fungicide, bactericide, or pesticide in production agriculture, farmers and growers must:
- Consult certified local agronomic extension agents and accredited plant pathology diagnostic laboratories.
- Strictly adhere to approved product label instructions, pre-harvest intervals (PHI), protective equipment protocols, and environmental safety regulations.
#   P l a n t _ I n f e c t i o n _ D i s e a s e _ D e t e c t i o n  
 #   P l a n t _ I n f e c t i o n _ D i s e a s e _ D e t e c t i o n  
 