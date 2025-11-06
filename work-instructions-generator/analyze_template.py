"""Script to analyze Excel template structure"""
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

template_path = r"c:\Users\Silviu\Desktop\New folder (7)\WI_Vxx_Denumire proiect_Operatie1.xlsx"

print("Analyzing template structure...\n")

wb = load_workbook(template_path)
ws = wb.active

print(f"Total rows: {ws.max_row}")
print(f"Total columns: {ws.max_column}\n")

# Find "Mod de lucru" section
print("=== Looking for 'Mod de lucru' section ===")
for row in range(100, 120):
    for col in range(1, 10):
        cell = ws.cell(row, col)
        if cell.value and "Mod de lucru" in str(cell.value):
            print(f"Found 'Mod de lucru' at row {row}, column {get_column_letter(col)}")
            break

# Find step headers
print("\n=== Looking for step structures ===")
for row in range(110, 150):
    for col in range(1, 10):
        cell = ws.cell(row, col)
        if cell.value:
            value = str(cell.value).strip()
            if "PASII PRINCIPALI" in value or "CE FACEM" in value:
                print(f"Row {row}, Col {get_column_letter(col)}: '{value}'")
            elif value.startswith("1.") or value.startswith("2.") or value.startswith("3."):
                print(f"Row {row}, Col {get_column_letter(col)}: Step description: '{value[:50]}...'")

# Find "Schimbare referinta"
print("\n=== Looking for 'Schimbare referinta' section ===")
for row in range(140, 160):
    for col in range(1, 10):
        cell = ws.cell(row, col)
        if cell.value and "Schimbare referinta" in str(cell.value):
            print(f"Found 'Schimbare referinta' at row {row}, column {get_column_letter(col)}")
            break

# Analyze merged cells in step area
print("\n=== Merged cells in step area (rows 110-150) ===")
for merged_range in ws.merged_cells.ranges:
    if 110 <= merged_range.min_row <= 150:
        print(f"Merged: {merged_range} (rows {merged_range.min_row}-{merged_range.max_row}, "
              f"cols {get_column_letter(merged_range.min_col)}-{get_column_letter(merged_range.max_col)})")

# Look for key column headers
print("\n=== Looking for column headers ===")
for row in range(110, 120):
    for col in range(1, 40):
        cell = ws.cell(row, col)
        if cell.value:
            value = str(cell.value).strip()
            if "PUNCTE" in value or "CHEIE" in value or "EFECTUL" in value or "NECONFORM" in value:
                print(f"Row {row}, Col {get_column_letter(col)}: '{value}'")

wb.close()
print("\n=== Analysis complete ===")
