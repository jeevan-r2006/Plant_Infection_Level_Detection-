"""
Report and Session Utilities for Plant Infection Detection.
Generates CSV reports, formats statistics, and manages session history logs.
"""

import io
import csv
import json
from datetime import datetime

def format_timestamp() -> str:
    """Returns current date and time formatted for agricultural logs."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def generate_csv_report(analysis_record: dict) -> str:
    """
    Generates a formatted CSV string summarizing an infection analysis run.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["================================================================"])
    writer.writerow(["Intelligent Pesticide Sprinkling Based on Plant Infection Report"])
    writer.writerow(["================================================================"])
    writer.writerow([])
    writer.writerow(["Parameter", "Value", "Unit / Description"])
    writer.writerow(["Report Generated", analysis_record.get('timestamp', format_timestamp()), "Local Time"])
    writer.writerow(["Image Source", analysis_record.get('source_name', 'Uploaded Image'), "Filename"])
    writer.writerow([])
    writer.writerow(["--- Leaf Area Metrics ---", "", ""])
    writer.writerow(["Total Leaf Area", analysis_record.get('total_leaf_pixels', 0), "Pixels"])
    writer.writerow(["Infected Area", analysis_record.get('infected_pixels', 0), "Pixels"])
    writer.writerow(["Healthy Area", analysis_record.get('healthy_pixels', 0), "Pixels"])
    writer.writerow(["Infection Percentage", f"{analysis_record.get('infection_percentage', 0.0)}%", "% of Total Leaf Area"])
    writer.writerow(["Healthy Percentage", f"{analysis_record.get('healthy_percentage', 0.0)}%", "% of Total Leaf Area"])
    writer.writerow(["Detected Lesion Clusters", analysis_record.get('num_patches', 0), "Patches"])
    writer.writerow([])
    writer.writerow(["--- Severity Classification ---", "", ""])
    writer.writerow(["Severity Category", analysis_record.get('severity_level', 'Unknown'), "Foliar Disease Tier"])
    writer.writerow(["Action Recommendation", analysis_record.get('action_summary', ''), "Agronomic Protocol"])
    writer.writerow(["Pesticide Spray Required", "YES" if analysis_record.get('spray_required', False) else "NO", "Decision"])
    writer.writerow([])
    writer.writerow(["--- Precision Spraying Efficiency ---", "", ""])
    writer.writerow(["Targeted Active Nozzles", analysis_record.get('active_nozzles', 0), "Nozzles ON"])
    writer.writerow(["Inactive / Idle Nozzles", analysis_record.get('inactive_nozzles', 0), "Nozzles OFF (Saved)"])
    writer.writerow(["Pesticide Saved vs Blanket Spray", f"{analysis_record.get('chemical_saved_pct', 0.0)}%", "Chemical Reduction"])
    writer.writerow([])
    writer.writerow(["Detailed Advice", analysis_record.get('recommendation', ''), ""])
    writer.writerow([])
    writer.writerow(["DISCLAIMER: Demonstration prototype only. Follow official product labels and agronomist guidance."])
    
    return output.getvalue()
