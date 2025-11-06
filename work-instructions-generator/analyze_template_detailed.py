"""Detailed analysis of template structure"""
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

template_path = r"c:\Users\Silviu\Desktop\New folder (7)\WI_Vxx_Denumire proiect_Operatie1.xlsx"

wb = load_workbook(template_path)
ws = wb.active

print("=== Detailed row analysis from 112 to 165 ===\n")

for row in range(112, 165):
    # Check columns A, M, Y for content
    col_a = ws.cell(row, 1).value  # Column A
    col_m = ws.cell(row, 13).value  # Column M
    col_y = ws.cell(row, 25).value  # Column Y

    content = []
    if col_a:
        content.append(f"A: {str(col_a)[:40]}")
    if col_m:
        content.append(f"M: {str(col_m)[:40]}")
    if col_y:
        content.append(f"Y: {str(col_y)[:40]}")

    if content:
        print(f"Row {row}: {' | '.join(content)}")

print("\n=== Analysis of step 1 vs step 2 structure ===")
print("\nStep 1 area (116-131):")
print("- Header at row 113-115")
print("- Image area: 116-128")
print("- Description area: 129-131")

print("\nStep 2 area (132-147):")
print("- Does it have its own header?")
for row in range(132, 148):
    col_a = ws.cell(row, 1).value
    if col_a and ("PASII" in str(col_a) or "PRINCIPAL" in str(col_a)):
        print(f"  Found header at row {row}: {col_a}")
        break
else:
    print("  No header found - shares header with step 1")

print("\n=== Merged cells detailed ===")
relevant_merges = []
for merged_range in ws.merged_cells.ranges:
    if 113 <= merged_range.min_row <= 165:
        relevant_merges.append({
            'range': str(merged_range),
            'rows': (merged_range.min_row, merged_range.max_row),
            'desc': f"Rows {merged_range.min_row}-{merged_range.max_row}"
        })

relevant_merges.sort(key=lambda x: x['rows'][0])
for merge in relevant_merges:
    print(f"{merge['range']}: {merge['desc']}")

wb.close()
