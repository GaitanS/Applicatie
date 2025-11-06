"""Excel generation service using openpyxl"""
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, TYPE_CHECKING
from copy import copy

from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.worksheet.pagebreak import Break
from PIL import Image

if TYPE_CHECKING:
    from ..work_instruction import WorkInstruction


class ExcelService:
    """Service for generating Excel work instructions from templates"""

    # Template structure constants - Based on analyzed template
    STEP_TEMPLATE_START_ROW = 116  # First row of step 1 (image starts here)
    STEP_BLOCK_ROWS = 16           # Number of rows per step (132 - 116 = 16)
    NEXT_SECTION_MARKER = "Schimbare referinta"  # Text that marks the next section

    # Cell locations within each step block
    # Step 1: rows 116-131 (image: A116:L128, desc: A129:L131)
    # Step 2: rows 132-147 (image: A132:L144, desc: A145:L147)

    STEP_IMAGE_ROW_START_OFFSET = 0     # Image starts at step_start_row + 0
    STEP_IMAGE_ROW_END_OFFSET = 12      # Image ends at step_start_row + 12 (rows 116-128 = 13 rows)

    STEP_DESCRIPTION_ROW_OFFSET = 13    # Description at step_start_row + 13 (row 129 for step 1)

    # Key points column (PUNCTE CHEIE)
    STEP_POINTS_COL_START = 'M'         # Column M
    STEP_POINTS_ROW_START_OFFSET = 0    # Points start at step_start_row + 0
    STEP_POINTS_ROW_END_OFFSET = 15     # Points end at step_start_row + 15

    # Effects column (EFECTUL NECONFORMITATII)
    STEP_EFFECT_COL_START = 'Y'         # Column Y
    STEP_EFFECT_ROW_START_OFFSET = 0    # Effects start at step_start_row + 0
    STEP_EFFECT_ROW_END_OFFSET = 15     # Effects end at step_start_row + 15

    # Image area dimensions for dynamic row height calculation
    IMAGE_AREA_COLUMNS = 12             # Columns A-L
    IMAGE_AREA_ROWS = 13                # Rows for image (e.g., 116-128)
    IMAGE_TARGET_WIDTH_PX = 710         # Target width in pixels (12 cols × 8.43 × 7)

    # Image margin in EMU (English Metric Units) for 5-pixel gap
    # 1 pixel ≈ 9525 EMU at 96 DPI, so 5 pixels ≈ 47625 EMU
    IMAGE_MARGIN_EMU = 47625            # 5-pixel margin around images for border visibility

    def __init__(self, template_path: Optional[str] = None):
        self.template_path = template_path

    def set_template_path(self, path: str) -> None:
        """Set the Excel template file path"""
        self.template_path = path

    def _write_to_cell(self, ws, cell_ref: str, value):
        """
        Safely write to a cell, handling merged cells

        Args:
            ws: worksheet
            cell_ref: cell reference (e.g., 'B2')
            value: value to write
        """
        try:
            # Try to write directly
            cell = ws[cell_ref]

            # Check if this cell is part of a merged range
            for merged_range in ws.merged_cells.ranges:
                if cell.coordinate in merged_range:
                    # Write to the top-left cell of the merged range
                    top_left_cell = merged_range.start_cell
                    ws[top_left_cell.coordinate].value = value
                    return

            # Not merged, write directly
            ws[cell_ref].value = value

        except Exception as e:
            print(f"Warning: Could not write to cell {cell_ref}: {e}")

    def _copy_row_format(self, ws: Worksheet, source_row: int, target_row: int):
        """Copy formatting from source row to target row"""
        for col in range(1, ws.max_column + 1):
            source_cell = ws.cell(source_row, col)
            target_cell = ws.cell(target_row, col)

            if source_cell.has_style:
                target_cell.font = copy(source_cell.font)
                target_cell.border = copy(source_cell.border)
                target_cell.fill = copy(source_cell.fill)
                target_cell.number_format = copy(source_cell.number_format)
                target_cell.protection = copy(source_cell.protection)
                target_cell.alignment = copy(source_cell.alignment)

    def _find_next_section_row(self, ws: Worksheet) -> int:
        """Find the row where the next section starts (after steps)"""
        for row in range(self.STEP_TEMPLATE_START_ROW, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row, col).value
                if cell_value and self.NEXT_SECTION_MARKER in str(cell_value):
                    return row
        return ws.max_row + 1

    def _move_section_down(self, ws: Worksheet, from_row: int, num_rows: int):
        """
        Move a section down by num_rows, preserving merged cells, formatting, and images

        Args:
            ws: worksheet
            from_row: starting row of section to move
            num_rows: number of rows to move down by
        """
        # Find the last row with content
        last_row = ws.max_row

        # FIRST: Move images that are in the section being moved
        # Images must be moved BEFORE cells to avoid anchor confusion
        images_to_adjust = []
        for img in ws._images:
            if hasattr(img, 'anchor') and hasattr(img.anchor, '_from'):
                # Get the row where this image starts (0-indexed, so add 1 for 1-indexed row)
                img_row = img.anchor._from.row + 1
                if img_row >= from_row:
                    images_to_adjust.append(img)

        # Adjust image anchors
        for img in images_to_adjust:
            # Move both from and to markers down
            img.anchor._from.row += num_rows
            if hasattr(img.anchor, 'to') and img.anchor.to:
                img.anchor.to.row += num_rows

        # Move merged cells that start at or after from_row
        merges_to_move = []
        for merged_range in list(ws.merged_cells.ranges):
            if merged_range.min_row >= from_row:
                # Unmerge first
                ws.unmerge_cells(str(merged_range))
                # Calculate new position
                merges_to_move.append({
                    'min_row': merged_range.min_row + num_rows,
                    'max_row': merged_range.max_row + num_rows,
                    'min_col': merged_range.min_col,
                    'max_col': merged_range.max_col
                })

        # Move cells from bottom to top to avoid overwriting
        for row in range(last_row, from_row - 1, -1):
            target_row = row + num_rows

            # Copy row height only if explicitly set
            source_height = ws.row_dimensions[row].height
            if source_height is not None:
                ws.row_dimensions[target_row].height = source_height
            else:
                # Set a default height to ensure row is visible
                ws.row_dimensions[target_row].height = 15

            # Ensure row is not hidden
            ws.row_dimensions[target_row].hidden = False

            # Move each cell
            for col in range(1, ws.max_column + 1):
                source_cell = ws.cell(row, col)
                target_cell = ws.cell(target_row, col)

                # Copy value
                target_cell.value = source_cell.value

                # Copy formatting
                if source_cell.has_style:
                    target_cell.font = copy(source_cell.font)
                    target_cell.border = copy(source_cell.border)
                    target_cell.fill = copy(source_cell.fill)
                    target_cell.number_format = copy(source_cell.number_format)
                    target_cell.protection = copy(source_cell.protection)
                    target_cell.alignment = copy(source_cell.alignment)

                # Clear source cell COMPLETELY (value AND formatting)
                source_cell.value = None
                from openpyxl.styles import Font, Border, PatternFill, Alignment
                source_cell.font = Font()
                source_cell.border = Border()
                source_cell.fill = PatternFill()
                source_cell.alignment = Alignment()

        # Re-apply merged cells at new positions
        for merge_info in merges_to_move:
            try:
                ws.merge_cells(
                    start_row=merge_info['min_row'],
                    start_column=merge_info['min_col'],
                    end_row=merge_info['max_row'],
                    end_column=merge_info['max_col']
                )
            except Exception as e:
                print(f"Warning: Could not re-merge cells: {e}")

    def _duplicate_step_block(self, ws: Worksheet, insert_at_row: int):
        """
        Duplicate the step template block by copying step 2 structure

        Args:
            ws: worksheet
            insert_at_row: row number where to create the new step block

        This copies step 2 (rows 132-147) as a template
        """
        # Use step 2 (rows 132-147) as template
        template_start = 132
        template_end = 147

        # Copy cell formatting and structure from template
        for offset in range(self.STEP_BLOCK_ROWS):
            source_row = template_start + offset
            target_row = insert_at_row + offset

            # Copy row height only if explicitly set (not None/auto)
            source_height = ws.row_dimensions[source_row].height
            if source_height is not None:
                ws.row_dimensions[target_row].height = source_height
            else:
                # Set a default height to ensure row is visible
                ws.row_dimensions[target_row].height = 15

            # Ensure row is not hidden
            ws.row_dimensions[target_row].hidden = False

            # Copy each cell
            for col in range(1, ws.max_column + 1):
                source_cell = ws.cell(source_row, col)
                target_cell = ws.cell(target_row, col)

                # Copy formatting only (not values)
                if source_cell.has_style:
                    target_cell.font = copy(source_cell.font)
                    target_cell.border = copy(source_cell.border)
                    target_cell.fill = copy(source_cell.fill)
                    target_cell.number_format = copy(source_cell.number_format)
                    target_cell.protection = copy(source_cell.protection)
                    target_cell.alignment = copy(source_cell.alignment)

        # Copy merged cells from template
        for merged_range in list(ws.merged_cells.ranges):
            if template_start <= merged_range.min_row <= template_end:
                # Calculate offset for new position
                row_offset = insert_at_row - template_start
                new_min_row = merged_range.min_row + row_offset
                new_max_row = merged_range.max_row + row_offset

                try:
                    ws.merge_cells(
                        start_row=new_min_row,
                        start_column=merged_range.min_col,
                        end_row=new_max_row,
                        end_column=merged_range.max_col
                    )
                except Exception as e:
                    print(f"Warning: Could not merge cells: {e}")

    def _is_step_data_cell(self, row: int, col: int) -> bool:
        """Check if a cell contains step-specific data that should be cleared"""
        # This is where step descriptions, images, etc. go - should be cleared
        # Adjust based on your template structure
        return False  # Keep template structure, we'll overwrite later

    def calculate_optimal_row_height(self, img: Image) -> float:
        """
        Calculate optimal row height to fit image perfectly

        Args:
            img: PIL Image object

        Returns:
            Row height in Excel points
        """
        # Calculate aspect ratio
        img_aspect_ratio = img.width / img.height

        # Calculate required height to maintain aspect ratio
        total_width_px = self.IMAGE_TARGET_WIDTH_PX
        required_height_px = total_width_px / img_aspect_ratio

        # Convert pixels to Excel points (1 point ≈ 1.33 pixels)
        required_height_points = required_height_px * 0.75

        # Distribute across rows
        row_height_points = required_height_points / self.IMAGE_AREA_ROWS

        # Clamp to Excel limits (min 15, max 409.5 points per row)
        row_height_points = max(15, min(row_height_points, 409.5))

        return row_height_points

    def resize_image_proportional(self, img: Image) -> Image:
        """
        Resize image maintaining aspect ratio based on target width

        Args:
            img: PIL Image object

        Returns:
            Resized PIL Image
        """
        aspect_ratio = img.width / img.height
        target_height = int(self.IMAGE_TARGET_WIDTH_PX / aspect_ratio)

        return img.resize(
            (self.IMAGE_TARGET_WIDTH_PX, target_height),
            Image.Resampling.LANCZOS
        )

    def apply_row_heights(self, ws: Worksheet, start_row: int, height_points: float):
        """
        Apply uniform height to image area rows

        Args:
            ws: Worksheet
            start_row: First row of image area (e.g., 116)
            height_points: Height in Excel points
        """
        for row in range(start_row, start_row + self.IMAGE_AREA_ROWS):
            ws.row_dimensions[row].height = height_points

    def configure_page_setup(self, ws: Worksheet):
        """
        Configure page setup for A4 printing with proper margins and orientation

        Args:
            ws: Worksheet to configure
        """
        # Set paper size to A4
        ws.page_setup.paperSize = ws.PAPERSIZE_A4

        # Set page orientation to portrait
        ws.page_setup.orientation = ws.ORIENTATION_PORTRAIT

        # Set margins (in inches: 1 inch = 2.54cm)
        ws.page_margins.left = 0.5
        ws.page_margins.right = 0.5
        ws.page_margins.top = 0.75
        ws.page_margins.bottom = 0.75
        ws.page_margins.header = 0.3
        ws.page_margins.footer = 0.3

        # Print settings
        ws.print_options.horizontalCentered = True  # Center content horizontally
        ws.print_options.verticalCentered = False

        # Fit to page settings (scale ALL columns to fit on 1 page width)
        # IMPORTANT: Don't set scale when using fitToWidth!
        ws.page_setup.fitToWidth = 1   # Fit all columns to 1 page width
        ws.page_setup.fitToHeight = False  # Let height flow naturally (multiple pages OK)

        # Print quality
        ws.page_setup.printQuality = 600  # DPI

    def generate(self, work_instruction: "WorkInstruction", output_path: str) -> tuple[bool, str]:
        """
        Generate Excel work instruction from template

        Returns:
            (success: bool, message: str)
        """
        # Lista pentru tracking fișiere temporare de imagine
        temp_files_to_cleanup = []

        try:
            # Validate work instruction
            is_valid, errors = work_instruction.is_valid()
            if not is_valid:
                return False, "Validare eșuată:\n" + "\n".join(errors)

            # Check template exists
            if not self.template_path or not os.path.exists(self.template_path):
                return False, "Template Excel nu este configurat sau nu există"

            # Load template
            wb = load_workbook(self.template_path)
            ws = wb.active  # First sheet (main work instruction)

            # Configure page setup for A4 printing
            self.configure_page_setup(ws)

            # Populate general info using safe write method
            gi = work_instruction.general_info
            # Based on Excel template structure from screenshot:
            # Row 1: Nr. referință produs finit (E1), Client (P1), Revizie/Data (AD1)
            # Row 2: Nr. echipament (B2), Denumire (P2)
            # Row 3: Operație (B3)
            self._write_to_cell(ws, 'E1', gi.product_reference)  # Nr. referință produs finit
            self._write_to_cell(ws, 'B2', gi.equipment_number)   # Nr. echipament
            self._write_to_cell(ws, 'P2', gi.denumire)           # Denumire
            self._write_to_cell(ws, 'B3', gi.operation)          # Operație
            self._write_to_cell(ws, 'P1', gi.client)             # Client (corectat la P1)
            self._write_to_cell(ws, 'AD1', gi.revizie_data)      # Revizie/Data

            # Write signature fields at the end of document (row 220)
            self._write_to_cell(ws, 'A220', gi.elaborat_de)      # Elaborat de
            self._write_to_cell(ws, 'I220', gi.verificat_de)     # Verificat de
            self._write_to_cell(ws, 'Q220', gi.aprobat_de)       # Aprobat de
            self._write_to_cell(ws, 'Y220', gi.avizat_ehs)       # Avizat EHS

            # Populate revision history on second sheet (if it exists)
            if len(wb.worksheets) >= 2:
                ws_history = wb.worksheets[1]  # Second sheet

                # Get current date for history entry
                current_date = datetime.now().strftime("%d.%m.%Y")

                # Write to revision history table starting at row 22
                # A22: Versiune (revizie/version number)
                self._write_to_cell(ws_history, 'A22', gi.revizie_data if gi.revizie_data else 'V01')

                # B22: Înregistrare (data)
                self._write_to_cell(ws_history, 'B22', current_date)

                # C22: Modificare (default: "Inițiere document")
                self._write_to_cell(ws_history, 'C22', 'Inițiere document')

                # D22: Creat de către
                self._write_to_cell(ws_history, 'D22', gi.elaborat_de)

                # E22: Data
                self._write_to_cell(ws_history, 'E22', current_date)

                # F22: Aprobat de către
                self._write_to_cell(ws_history, 'F22', gi.aprobat_de)

                # G22: Data
                self._write_to_cell(ws_history, 'G22', current_date)

                print(f"Revision history populated on sheet 2: Version {gi.revizie_data}, Date {current_date}")

            # Find where "Schimbare referinta" section starts (row 148 in template)
            next_section_row = self._find_next_section_row(ws)

            # Template already has 2 step blocks (rows 116-131 and 132-147)
            # We need to add more blocks if there are more than 2 steps
            num_steps = len(work_instruction.steps)
            num_template_steps = 2  # Template has 2 steps predefined

            if num_steps > num_template_steps:
                # Need to add more step blocks
                steps_to_add = num_steps - num_template_steps
                total_rows_to_add = steps_to_add * self.STEP_BLOCK_ROWS

                # CRITICAL: FIRST move "Schimbare referinta" section down to make room
                self._move_section_down(ws, next_section_row, total_rows_to_add)

                # THEN: Create new step blocks in the freed space
                for i in range(steps_to_add):
                    # Calculate where to insert this new step
                    # Steps 1-2 are at 116-147, so step 3 starts at 148, step 4 at 164, etc.
                    new_step_row = next_section_row + (i * self.STEP_BLOCK_ROWS)

                    # Duplicate step structure at this position
                    self._duplicate_step_block(ws, new_step_row)

            # Now populate each step
            for i, step in enumerate(work_instruction.steps):
                step_start_row = self.STEP_TEMPLATE_START_ROW + (i * self.STEP_BLOCK_ROWS)

                # Write step description in the bottom merged cell (A129:L131 for step 1)
                desc_row = step_start_row + self.STEP_DESCRIPTION_ROW_OFFSET
                step_text = f"{step.number}. {step.description}"
                # Description is in column A of the merged cell
                self._write_to_cell(ws, f'A{desc_row}', step_text)

                # Write key points in PUNCTE CHEIE column (M)
                if step.key_points:
                    # Write to the start of the points area
                    points_row = step_start_row + self.STEP_POINTS_ROW_START_OFFSET
                    self._write_to_cell(ws, f'{self.STEP_POINTS_COL_START}{points_row}', step.key_points)

                # Write effect in EFECTUL NECONFORMITATII column (Y)
                if step.effect:
                    # Write to the start of the effect area
                    effect_row = step_start_row + self.STEP_EFFECT_ROW_START_OFFSET
                    self._write_to_cell(ws, f'{self.STEP_EFFECT_COL_START}{effect_row}', step.effect)

                # Add image if exists - insert in the image area (A116:L128 for step 1)
                if step.has_image():
                    temp_img_path = None
                    try:
                        # Load original image
                        img = Image.open(step.image_path)

                        # Calculate optimal row height for this image's aspect ratio
                        optimal_row_height = self.calculate_optimal_row_height(img)

                        # Apply row heights to image area rows
                        image_start_row = step_start_row + self.STEP_IMAGE_ROW_START_OFFSET
                        self.apply_row_heights(ws, image_start_row, optimal_row_height)

                        # Resize image proportionally to fit target width
                        img_resized = self.resize_image_proportional(img)

                        # Save temporary resized image with absolute path
                        temp_dir = Path(output_path).parent
                        # Ensure the directory exists
                        temp_dir.mkdir(parents=True, exist_ok=True)

                        temp_img_path = str(temp_dir / f"temp_img_{i}.png")
                        img_resized.save(temp_img_path)

                        # Add to cleanup list - will be deleted AFTER wb.save()
                        temp_files_to_cleanup.append(temp_img_path)

                        # Create Excel image object
                        xl_img = XLImage(temp_img_path)

                        # Set exact dimensions to match resized image
                        xl_img.width = img_resized.width
                        xl_img.height = img_resized.height

                        # Create a TwoCellAnchor to embed image in cell range
                        from openpyxl.drawing.spreadsheet_drawing import TwoCellAnchor, AnchorMarker
                        from openpyxl.utils import get_column_letter

                        # Define the cell range for the image (A116:L128 for step 1)
                        # Top-left corner
                        from_col = 0  # Column A (0-indexed)
                        from_row = image_start_row - 1  # Row 116 (0-indexed)

                        # Bottom-right corner (after 12 columns and 13 rows)
                        to_col = from_col + self.IMAGE_AREA_COLUMNS  # Column L
                        to_row = from_row + self.IMAGE_AREA_ROWS  # Row 128

                        # Create anchor markers with 5-pixel margin for border visibility
                        from_marker = AnchorMarker(
                            col=from_col,
                            row=from_row,
                            colOff=self.IMAGE_MARGIN_EMU,   # Left/top margin
                            rowOff=self.IMAGE_MARGIN_EMU
                        )
                        to_marker = AnchorMarker(
                            col=to_col,
                            row=to_row,
                            colOff=-self.IMAGE_MARGIN_EMU,  # Right/bottom margin (negative)
                            rowOff=-self.IMAGE_MARGIN_EMU
                        )

                        # Create TwoCellAnchor with "oneCell" edit mode
                        # This makes the image move and size with cells (embedded behavior)
                        xl_img.anchor = TwoCellAnchor(editAs='oneCell', _from=from_marker, to=to_marker)

                        # Add image to worksheet
                        ws.add_image(xl_img)

                        print(f"Image for step {step.number}: "
                              f"{img.width}x{img.height} -> "
                              f"{img_resized.width}x{img_resized.height}, "
                              f"row height: {optimal_row_height:.1f} points")

                    except Exception as e:
                        print(f"Warning: Could not add image for step {step.number}: {e}")

                        # In case of error, clean up immediately (rollback)
                        if temp_img_path and os.path.exists(temp_img_path):
                            try:
                                os.remove(temp_img_path)
                                # Remove from cleanup list if it was added
                                if temp_img_path in temp_files_to_cleanup:
                                    temp_files_to_cleanup.remove(temp_img_path)
                            except Exception as cleanup_err:
                                print(f"Warning: Could not delete temp file: {cleanup_err}")

            # Configure print area to include all content
            # Use worksheet's max_row to find the actual last row with content
            last_content_row = ws.max_row
            # Set print area to include all columns (A-AD) and all rows
            ws.print_area = f'A1:AD{last_content_row}'
            print(f"Print area configured: A1:AD{last_content_row}")

            # Save workbook - openpyxl reads the images HERE
            wb.save(output_path)

            # NOW it's safe to clean up temporary image files
            for temp_file in temp_files_to_cleanup:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                        print(f"Cleaned up temp file: {temp_file}")
                except Exception as e:
                    print(f"Warning: Could not delete temp file {temp_file}: {e}")

            return True, f"Work Instruction generat cu succes:\n{output_path}"

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error details:\n{error_details}")

            # Clean up temp files in case of general error
            for temp_file in temp_files_to_cleanup:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except:
                    pass  # Ignore cleanup errors during error handling

            return False, f"Eroare la generarea Excel: {str(e)}"

    @staticmethod
    def get_default_output_path(work_instruction: "WorkInstruction") -> str:
        """Generate default output file path"""
        gi = work_instruction.general_info
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Create filename from product reference and operation
        product = gi.product_reference.replace(" ", "_")[:30]
        operation = gi.operation.replace(" ", "_")[:30]

        filename = f"WI_{product}_{operation}_{timestamp}.xlsx"

        # Save to Documents folder
        documents = Path.home() / "Documents" / "Work Instructions"
        documents.mkdir(parents=True, exist_ok=True)

        return str(documents / filename)
