from typing import Dict, Any, List

def validate_totals(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Implements the 'Pay Right' logic.
    1. Sums all line items.
    2. Compares with extracted total.
    3. Checks for double counting or missing tax.
    """
    
    line_items = []
    for page in data.get("pagewise_line_items", []):
        line_items.extend(page.get("bill_items", []))
        
    calculated_total = sum(item.get("item_amount", 0.0) for item in line_items)
    extracted_total = data.get("extracted_bill_total", 0.0)
    tax_amount = data.get("tax_amount", 0.0)
    
    # Precision tolerance
    tolerance = 1.0
    
    status = "VERIFIED"
    notes = []
    
    diff = abs(calculated_total - extracted_total)
    
    if diff > tolerance:
        status = "MISMATCH"
        
        # Diagnostic 1: Did we miss tax?
        if abs((calculated_total + tax_amount) - extracted_total) < tolerance:
            status = "VERIFIED_WITH_TAX"
            notes.append("Total matches when tax is added.")
            data["reconciled_amount"] = calculated_total + tax_amount
            
        # Diagnostic 2: Double Counting Check
        # Check if any single item accounts for the difference (likely a sub-total)
        else:
            potential_subtotal = None
            for item in line_items:
                # If removing this item fixes the sum
                if abs((calculated_total - item.get("item_amount", 0.0)) - extracted_total) < tolerance:
                    potential_subtotal = item
                    break
            
            if potential_subtotal:
                status = "FIXED_DOUBLE_COUNTING"
                notes.append(f"Removed likely sub-total: {potential_subtotal.get('item_name')}")
                # Remove the item from the list
                line_items.remove(potential_subtotal)
                # Update the structure
                # Note: This is a simplified removal, in production we'd need to map back to page/index
                data["reconciled_amount"] = extracted_total
            else:
                notes.append(f"Calculated {calculated_total} != Extracted {extracted_total}")
                data["reconciled_amount"] = calculated_total # Trust the math over the extraction
    else:
        data["reconciled_amount"] = calculated_total

    data["validation_status"] = status
    data["validation_notes"] = notes
    
    return data
