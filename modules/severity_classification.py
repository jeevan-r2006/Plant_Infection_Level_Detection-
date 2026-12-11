"""
Module 6: Infection Severity Classification
Classifies the infection severity level based on configurable percentage thresholds:
- 0%: Healthy
- 1–10%: Mild Infection
- 11–30%: Moderate Infection
- Above 30%: Severe Infection

Includes visual badge colors, agronomic action recommendations, and prototype safety disclaimers.
"""

def classify_severity(
    infection_percentage: float,
    thresholds: dict = None
) -> dict:
    """
    Determines severity category and recommended precision spraying action.
    
    Parameters:
        infection_percentage: Float percentage [0.0 - 100.0].
        thresholds: Optional dict specifying 'mild_max', 'moderate_max'.
        
    Returns:
        dict containing:
            - 'level': 'Healthy', 'Mild Infection', 'Moderate Infection', or 'Severe Infection'
            - 'color': Hex color code
            - 'status_class': CSS class tag ('healthy', 'mild', 'moderate', 'severe')
            - 'recommendation': Precision spraying recommendation
            - 'action_summary': Short action title
            - 'spray_required': Boolean flag
    """
    if thresholds is None:
        thresholds = {
            'healthy_max': 1.5,
            'mild_max': 10.0,
            'moderate_max': 30.0
        }

    healthy_max = thresholds.get('healthy_max', 0.0)
    mild_max = thresholds.get('mild_max', 10.0)
    moderate_max = thresholds.get('moderate_max', 30.0)

    if infection_percentage <= healthy_max:
        return {
            'level': 'Healthy',
            'color': '#2e7d32', # Forest Green
            'status_class': 'healthy',
            'action_summary': 'No Spray Needed',
            'recommendation': 'Leaf is in optimal health with no detectable infection. Maintain standard organic nutrition and monitoring.',
            'spray_required': False,
            'pesticide_mode': 'NO_SPRAY'
        }
    elif infection_percentage <= mild_max:
        return {
            'level': 'Mild Infection',
            'color': '#f9a825', # Amber / Yellow-Green
            'status_class': 'mild',
            'action_summary': 'Targeted Spot Spray (Biological/Organic)',
            'recommendation': f'Minor localized infection ({infection_percentage}%). Recommend targeted micro-spraying only on detected lesions using mild organic bio-fungicide or neem-based spray.',
            'spray_required': True,
            'pesticide_mode': 'MICRO_SPOT_SPRAY'
        }
    elif infection_percentage <= moderate_max:
        return {
            'level': 'Moderate Infection',
            'color': '#ef6c00', # Deep Orange
            'status_class': 'moderate',
            'action_summary': 'Precision Targeted Chemical / Fungicide Spray',
            'recommendation': f'Noticeable foliar disease spread ({infection_percentage}%). Activate targeted sector nozzles to treat infected clusters directly, avoiding healthy leaf tissue.',
            'spray_required': True,
            'pesticide_mode': 'TARGETED_SECTOR_SPRAY'
        }
    else:
        return {
            'level': 'Severe Infection',
            'color': '#c62828', # Crimson Red
            'status_class': 'severe',
            'action_summary': 'High Priority Localized Intervention / Pruning',
            'recommendation': f'Severe foliar necrosis/blight ({infection_percentage}%). Extensive infected leaf tissue. Execute targeted treatment; consider quarantining or selectively pruning heavily damaged foliage.',
            'spray_required': True,
            'pesticide_mode': 'INTENSIVE_LOCALIZED_SPRAY'
        }

AGRICULTURAL_DISCLAIMER = (
    "⚠️ PROTOTYPE DEMONSTRATION NOTICE: "
    "Severity levels and spraying simulations are prototype estimates for computer vision demonstration only. "
    "Actual pesticide application, dosages, dilution ratios, and safety protocols must follow manufacturer labels, "
    "local agricultural extension recommendations, and certified agronomist counsel."
)
