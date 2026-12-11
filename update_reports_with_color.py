"""
Updates both Academic and CEP reports by replacing monochrome image assets with
vibrant, high-resolution (300 DPI) full-color diagrams and authentic color logos,
while preserving 100% of the document's academic layout, font formatting,
table structures, XML page borders, and student/guide metadata.
"""

import os
import zipfile
import shutil

ASSETS_DIR = "report_assets"

ACADEMIC_SRC = r"C:/Users/jeeva/.gemini/antigravity/brain/c9e54ea5-cfe9-4f7d-86fc-da4df213604b/.user_uploaded/media_1795625956832_478dd200.docx"
CEP_SRC = r"C:/Users/jeeva/.gemini/antigravity/brain/c9e54ea5-cfe9-4f7d-86fc-da4df213604b/.user_uploaded/media_1795625956849_002042ba.docx"

ACADEMIC_OUTPUT = "Intelligent_Pesticide_Sprinkling_Academic_Report.docx"
PROJECT_OUTPUT = "Intelligent_Pesticide_Sprinkling_Project_Report.docx"
CEP_OUTPUT = "Intelligent_Pesticide_Sprinkling_CEP_Report.docx"

# Color image maps
academic_image_map = {
    "word/media/image8.png": os.path.join(ASSETS_DIR, "vtu_logo_color_clean.png"),
    "word/media/image9.png": os.path.join(ASSETS_DIR, "ncet_logo_color_clean.png"),
    "word/media/image3.png": os.path.join(ASSETS_DIR, "architecture_workflow_diagram_color.png"),
    "word/media/image4.png": os.path.join(ASSETS_DIR, "pipeline_stages_figure_color.png"),
    "word/media/image5.png": os.path.join(ASSETS_DIR, "spray_grid_visualization_color.png"),
    "word/media/image6.png": os.path.join(ASSETS_DIR, "confusion_matrix_color.png"),
    "word/media/image7.png": os.path.join(ASSETS_DIR, "performance_metrics_chart_color.png"),
}

cep_image_map = {
    "word/media/image8.png": os.path.join(ASSETS_DIR, "vtu_logo_color_clean.png"),
    "word/media/image9.png": os.path.join(ASSETS_DIR, "ncet_logo_color_clean.png"),
    "word/media/image3.png": os.path.join(ASSETS_DIR, "architecture_workflow_diagram_color.png"),
    "word/media/image4.png": os.path.join(ASSETS_DIR, "pipeline_stages_figure_color.png"),
    "word/media/image5.png": os.path.join(ASSETS_DIR, "spray_grid_visualization_color.png"),
    "word/media/image6.png": os.path.join(ASSETS_DIR, "performance_metrics_chart_color.png"),
    "word/media/image7.png": os.path.join(ASSETS_DIR, "confusion_matrix_color.png"),
}

def update_docx_package(src_path, dst_path, image_map, text_replacements=None):
    """
    Replaces specified images and performs text replacements in word/document.xml
    without modifying any WordprocessingML styles, borders, or document structures.
    """
    temp_dst = dst_path + ".tmp"
    with zipfile.ZipFile(src_path, 'r') as src_zip:
        with zipfile.ZipFile(temp_dst, 'w', compression=zipfile.ZIP_DEFLATED) as dst_zip:
            for item in src_zip.infolist():
                if item.filename in image_map:
                    color_img_path = image_map[item.filename]
                    with open(color_img_path, 'rb') as f_img:
                        img_data = f_img.read()
                    dst_zip.writestr(item.filename, img_data)
                    print(f"  [+] Replaced {item.filename} with {color_img_path} ({len(img_data)/1024:.1f} KB)")
                elif item.filename == "word/document.xml" and text_replacements:
                    xml_content = src_zip.read(item.filename).decode('utf-8')
                    for old_text, new_text in text_replacements.items():
                        count = xml_content.count(old_text)
                        xml_content = xml_content.replace(old_text, new_text)
                        print(f"  [+] Text replacement: '{old_text}' -> '{new_text}' (occurrences: {count})")
                    dst_zip.writestr(item, xml_content.encode('utf-8'))
                else:
                    data = src_zip.read(item.filename)
                    dst_zip.writestr(item, data)
    
    # Safely replace destination
    if os.path.exists(dst_path):
        os.remove(dst_path)
    os.rename(temp_dst, dst_path)
    size_kb = os.path.getsize(dst_path) / 1024
    print(f"[✓] Created: {dst_path} ({size_kb:.1f} KB)\n")

def main():
    print("=" * 70)
    print("UPDATING FINAL REPORTS WITH FULL-COLOR VISUAL ASSETS")
    print("=" * 70)

    # 1. Update Academic Report
    print("\n[1/3] Processing Academic Project Report...")
    academic_replacements = {
        " (Monochrome)": "",
        " (Monochrome Hatching)": ""
    }
    update_docx_package(ACADEMIC_SRC, ACADEMIC_OUTPUT, academic_image_map, academic_replacements)

    # Also synchronize to Project Report alternative name
    print("[2/3] Synchronizing to Alternative Project Report Name...")
    shutil.copyfile(ACADEMIC_OUTPUT, PROJECT_OUTPUT)
    print(f"[✓] Synchronized: {PROJECT_OUTPUT} ({os.path.getsize(PROJECT_OUTPUT)/1024:.1f} KB)\n")

    # 2. Update Complex Engineering Problem (CEP) Report
    print("[3/3] Processing Complex Engineering Problem (CEP) Report...")
    update_docx_package(CEP_SRC, CEP_OUTPUT, cep_image_map)

    print("=" * 70)
    print("ALL REPORTS SUCCESSFULLY UPDATED WITH FULL-COLOR FIGURES & LOGOS!")
    print("=" * 70)

if __name__ == "__main__":
    main()
