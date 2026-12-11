"""
Image and Visualization Utilities for Plant Infection Detection.
Handles PIL <-> OpenCV conversion, side-by-side diagnostic figures,
and animated GIF creation for spraying simulation.
"""

import cv2
import numpy as np
from PIL import Image, ImageOps
import io
import os
import matplotlib.pyplot as plt

def load_and_validate_image(source, default_name: str = "leaf_image.jpg") -> dict:
    """
    Safely loads, validates, and decodes an image from an UploadedFile,
    CameraInput, file path, bytes, or existing PIL Image.
    
    Ensures:
    1. Safe reading of raw byte buffers without corrupting pointer positions.
    2. Proper EXIF orientation handling so mobile/webcam photos aren't rotated.
    3. RGB color validation for high-fidelity UI rendering.
    4. Independent BGR numpy array copy strictly prepared for OpenCV pipelines.
    5. Detailed metadata extraction (dimensions, format, file size).
    
    Returns:
        dict containing:
            - 'success': bool
            - 'original_rgb': PIL.Image (RGB mode for Streamlit display)
            - 'bgr_array': np.ndarray (uint8 BGR array for OpenCV processing)
            - 'width': int
            - 'height': int
            - 'channels': int
            - 'format': str ('JPEG', 'PNG', etc.)
            - 'filesize_kb': float
            - 'filename': str
            - 'error': str or None
    """
    try:
        raw_bytes = None
        filename = default_name
        fmt = "JPEG"

        # Case 1: Streamlit UploadedFile or CameraInput
        if hasattr(source, "read") or hasattr(source, "getvalue"):
            filename = getattr(source, "name", default_name)
            if hasattr(source, "seek"):
                source.seek(0)
            if hasattr(source, "getvalue"):
                raw_bytes = source.getvalue()
            else:
                raw_bytes = source.read()
            if hasattr(source, "seek"):
                source.seek(0)

        # Case 2: String file path
        elif isinstance(source, (str, os.PathLike)):
            if not os.path.exists(source):
                return {
                    'success': False,
                    'error': f"File does not exist at path: {source}",
                    'original_rgb': None,
                    'bgr_array': None
                }
            filename = os.path.basename(source)
            with open(source, "rb") as f:
                raw_bytes = f.read()

        # Case 3: Raw bytes or bytearray
        elif isinstance(source, (bytes, bytearray)):
            raw_bytes = bytes(source)

        # Case 4: Already a PIL Image
        elif isinstance(source, Image.Image):
            pil_rgb = source.convert("RGB")
            bgr_arr = cv2.cvtColor(np.array(pil_rgb), cv2.COLOR_RGB2BGR)
            return {
                'success': True,
                'original_rgb': pil_rgb,
                'bgr_array': bgr_arr.copy(),
                'width': pil_rgb.width,
                'height': pil_rgb.height,
                'channels': 3,
                'format': source.format or "JPEG",
                'filesize_kb': round(len(bgr_arr.tobytes()) / 1024, 1),
                'filename': filename,
                'error': None
            }

        # Case 5: Already an OpenCV / Numpy array
        elif isinstance(source, np.ndarray):
            if len(source.shape) == 2:
                bgr_arr = cv2.cvtColor(source, cv2.COLOR_GRAY2BGR)
            elif source.shape[2] == 4:
                bgr_arr = cv2.cvtColor(source, cv2.COLOR_BGRA2BGR)
            else:
                bgr_arr = source.copy()
            pil_rgb = Image.fromarray(cv2.cvtColor(bgr_arr, cv2.COLOR_BGR2RGB))
            return {
                'success': True,
                'original_rgb': pil_rgb,
                'bgr_array': bgr_arr.copy(),
                'width': bgr_arr.shape[1],
                'height': bgr_arr.shape[0],
                'channels': 3,
                'format': "NUMPY_ARRAY",
                'filesize_kb': round(bgr_arr.nbytes / 1024, 1),
                'filename': filename,
                'error': None
            }
        else:
            return {
                'success': False,
                'error': f"Unsupported image source type: {type(source)}",
                'original_rgb': None,
                'bgr_array': None
            }

        if not raw_bytes or len(raw_bytes) == 0:
            return {
                'success': False,
                'error': "Image buffer is empty (0 bytes received).",
                'original_rgb': None,
                'bgr_array': None
            }

        # Decode via Pillow safely
        try:
            pil_raw = Image.open(io.BytesIO(raw_bytes))
            # Handle orientation tag from phones/cameras
            try:
                pil_raw = ImageOps.exif_transpose(pil_raw)
            except Exception:
                pass
            
            fmt = pil_raw.format or "JPEG"
            pil_rgb = pil_raw.convert("RGB")
        except Exception as pil_err:
            # Fallback to OpenCV imdecode
            np_buf = np.frombuffer(raw_bytes, dtype=np.uint8)
            cv_img = cv2.imdecode(np_buf, cv2.IMREAD_COLOR)
            if cv_img is None:
                return {
                    'success': False,
                    'error': f"Failed to decode image data: {str(pil_err)}",
                    'original_rgb': None,
                    'bgr_array': None
                }
            pil_rgb = Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))
            fmt = "OPENCV_DECODED"

        # Validate minimum dimensions
        w, h = pil_rgb.size
        if w < 10 or h < 10:
            return {
                'success': False,
                'error': f"Image dimensions too small ({w}x{h} px). Expected at least 10x10 px.",
                'original_rgb': None,
                'bgr_array': None
            }

        # Produce independent BGR array copy for OpenCV
        rgb_arr = np.array(pil_rgb)
        bgr_arr = cv2.cvtColor(rgb_arr, cv2.COLOR_RGB2BGR)

        return {
            'success': True,
            'original_rgb': pil_rgb,
            'bgr_array': bgr_arr.copy(),
            'width': w,
            'height': h,
            'channels': 3,
            'format': fmt,
            'filesize_kb': round(len(raw_bytes) / 1024, 1),
            'filename': filename,
            'error': None
        }

    except Exception as e:
        return {
            'success': False,
            'error': f"Unexpected error during image loading: {str(e)}",
            'original_rgb': None,
            'bgr_array': None
        }

def cv2_to_pil(img_bgr: np.ndarray) -> Image.Image:
    """Converts OpenCV BGR or Grayscale/Binary array to PIL Image."""
    if len(img_bgr.shape) == 2:
        return Image.fromarray(img_bgr)
    rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)

def pil_to_cv2(pil_img: Image.Image) -> np.ndarray:
    """Converts a PIL Image to OpenCV BGR array."""
    rgb = np.array(pil_img.convert('RGB'))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

def create_pipeline_comparison_figure(
    original_rgb: np.ndarray,
    preprocessed_rgb: np.ndarray,
    leaf_mask: np.ndarray,
    infection_mask: np.ndarray,
    segmented_rgb: np.ndarray,
    spray_sim_rgb: np.ndarray
) -> plt.Figure:
    """
    Creates a publication-quality 2x3 grid comparison figure showing the end-to-end
    Computer Vision pipeline stages.
    """
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.patch.set_facecolor('#ffffff')

    titles = [
        "1. Original Input Image",
        "2. Preprocessed (Denoised + CLAHE)",
        "3. Segmented Leaf Mask (Otsu & HSV)",
        "4. Infection Mask (Foliar Disease)",
        "5. Infection Segmented & Bounded",
        "6. Targeted Spraying Simulation"
    ]
    
    images = [
        original_rgb,
        preprocessed_rgb,
        leaf_mask,
        infection_mask,
        segmented_rgb,
        spray_sim_rgb
    ]
    
    cmaps = [None, None, 'gray', 'gray', None, None]

    for ax, title, img, cmap in zip(axes.flat, titles, images, cmaps):
        if cmap:
            ax.imshow(img, cmap=cmap)
        else:
            ax.imshow(img)
        ax.set_title(title, fontsize=12, fontweight='bold', color='#1b5e20', pad=10)
        ax.axis('off')

    plt.tight_layout()
    return fig

def create_spray_animation_gif(frames_bgr: list[np.ndarray], duration_ms: int = 200) -> bytes:
    """
    Creates an in-memory animated GIF from a sequence of BGR frames.
    """
    pil_frames = [cv2_to_pil(f) for f in frames_bgr]
    if not pil_frames:
        return b""
    
    buf = io.BytesIO()
    pil_frames[0].save(
        buf,
        format='GIF',
        save_all=True,
        append_images=pil_frames[1:],
        duration=duration_ms,
        loop=0
    )
    buf.seek(0)
    return buf.getvalue()
