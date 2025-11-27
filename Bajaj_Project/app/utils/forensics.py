from typing import Dict, Any, List
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

def detect_font_inconsistency(ocr_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyzes bounding box heights to detect inserted text (Fraud).
    """
    fraud_report = {
        "is_fraud_suspected": False,
        "warnings": []
    }
    
    # Placeholder: In a real scenario, we'd parse the 'blocks' from Azure/Google Vision
    # For this demo, we'll simulate the logic
    
    # Simulated extraction of number heights
    # In reality: iterate over ocr_data['readResults'][0]['lines']...
    
    # Example: Most numbers are 20px high. The 'Total' is 25px high.
    number_heights = [20, 21, 20, 19, 20, 21, 20, 25] 
    
    if not number_heights:
        return fraud_report
        
    if HAS_NUMPY:
        median_height = np.median(number_heights)
        std_dev = np.std(number_heights)
    else:
        # Simple pure python implementation
        sorted_heights = sorted(number_heights)
        n = len(sorted_heights)
        mid = n // 2
        if n % 2 == 0:
            median_height = (sorted_heights[mid - 1] + sorted_heights[mid]) / 2
        else:
            median_height = sorted_heights[mid]
            
        mean = sum(number_heights) / n
        variance = sum((x - mean) ** 2 for x in number_heights) / n
        std_dev = variance ** 0.5
    
    # If the max height (likely the total) is significantly larger than median
    if max(number_heights) > median_height + (2 * std_dev):
        fraud_report["is_fraud_suspected"] = True
        fraud_report["warnings"].append("Font size anomaly detected in numeric fields.")
        
    return fraud_report
