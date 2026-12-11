"""
Module 5: Infection Percentage & Area Calculation
Quantifies total leaf area, infected lesion area, healthy area, and computes the exact
infection percentage, while strictly excluding background pixels.
"""

import cv2
import numpy as np

def calculate_leaf_metrics(leaf_mask: np.ndarray, infection_mask: np.ndarray) -> dict:
    """
    Calculates pixel-accurate leaf and infection metrics.
    
    Infection Percentage = (Infected Area / Total Leaf Area) * 100
    
    Parameters:
        leaf_mask: Binary mask of total leaf (255 for leaf, 0 for background).
        infection_mask: Binary mask of infected regions (255 for infected, 0 elsewhere).
        
    Returns:
        dict containing:
            - 'total_leaf_pixels': Total pixels occupied by the leaf
            - 'infected_pixels': Pixels occupied by disease lesions within leaf
            - 'healthy_pixels': Total leaf pixels minus infected pixels
            - 'infection_percentage': Percentage of infected leaf area [0.0 - 100.0]
            - 'healthy_percentage': Percentage of healthy leaf area [0.0 - 100.0]
            - 'has_leaf': Boolean indicating whether a valid leaf was found
    """
    if leaf_mask is None or cv2.countNonZero(leaf_mask) == 0:
        return {
            'total_leaf_pixels': 0,
            'infected_pixels': 0,
            'healthy_pixels': 0,
            'infection_percentage': 0.0,
            'healthy_percentage': 0.0,
            'has_leaf': False
        }

    total_leaf_pixels = int(cv2.countNonZero(leaf_mask))
    
    # Ensure infection pixels are strictly inside leaf mask
    bounded_infection = cv2.bitwise_and(infection_mask, leaf_mask)
    infected_pixels = int(cv2.countNonZero(bounded_infection))
    
    # Healthy area cannot be negative
    healthy_pixels = max(0, total_leaf_pixels - infected_pixels)
    
    if total_leaf_pixels > 0:
        infection_percentage = round((infected_pixels / total_leaf_pixels) * 100.0, 2)
        healthy_percentage = round(100.0 - infection_percentage, 2)
    else:
        infection_percentage = 0.0
        healthy_percentage = 0.0

    return {
        'total_leaf_pixels': total_leaf_pixels,
        'infected_pixels': infected_pixels,
        'healthy_pixels': healthy_pixels,
        'infection_percentage': infection_percentage,
        'healthy_percentage': healthy_percentage,
        'has_leaf': True
    }
