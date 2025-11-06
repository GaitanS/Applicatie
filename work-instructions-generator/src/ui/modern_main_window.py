"""Modern main window with sidebar navigation and improved UX"""
import os
from datetime import datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QTextEdit, QTabWidget, QFileDialog,
    QMessageBox, QDialog, QFormLayout, QStackedWidget, QFrame, QSplitter
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction

from ..models.work_instruction import WorkInstruction
from ..services.excel_service import ExcelService
from ..services.draft_service import DraftService
from ..services.config_service import ConfigService
from .sidebar_widget import SidebarWidget
from .modern_step_card import ModernStepCard
from .dialogs import DraftRecoveryDialog, SettingsDialog


class ModernMainWindow(QMainWindow):
    """Modern main window with enhanced UI/UX"""

    def __init__(self):
        super().__init__()
        self.work_instruction = WorkInstruction()
        self.config_service = ConfigService()
        self.draft_service = DraftService()
        self.excel_service = ExcelService(self.config_service.get_template_path())

        self.current_step_index = -1
        self.current_step_card: Optional[ModernStepCard] = None
        self.autosave_timer = None

        self.init_ui()
        self.setup_autosave()
        self.check_for_draft()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Work Instructions Generator - Modern UI")
        self.setGeometry(100, 100, 1600, 1000)

        # Set modern dark theme stylesheet with Segoe UI font
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1f2e;
                font-family: 'Segoe UI', 'Inter', sans-serif;
            }
            * {
                font-family: 'Segoe UI', 'Inter', sans-serif;
            }
        """)

        # Create menu bar
        self.create_menu_bar()

        # Central widget with splitter
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Create horizontal splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #3b3d4f;
            }
            QSplitter::handle:hover {
                background-color: #8b5cf6;
            }
        """)

        # Sidebar (left) - resizable
        self.sidebar = SidebarWidget()
        self.sidebar.step_selected.connect(self.on_step_selected)
        self.sidebar.add_step_requested.connect(self.add_step)
        self.sidebar.delete_step_requested.connect(self.remove_step)
        splitter.addWidget(self.sidebar)

        # Main content area (right)
        content_area = self.create_content_area()
        splitter.addWidget(content_area)

        # Set initial sizes (sidebar: 350px, content: rest)
        splitter.setSizes([350, 1250])

        main_layout.addWidget(splitter)

        # Status bar - dark theme
        self.statusBar().setStyleSheet("""
            QStatusBar {
                background-color: #252636;
                color: #9ca3af;
                font-weight: 500;
                padding: 8px;
                border-top: 1px solid #3b3d4f;
                font-size: 13px;
            }
        """)
        self.statusBar().showMessage("Pregătit")

    def create_menu_bar(self):
        """Create application menu bar - CLEAN"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #252636;
                color: #e5e7eb;
                padding: 4px;
                border-bottom: 1px solid #3b3d4f;
            }
            QMenuBar::item {
                background-color: transparent;
                color: #e5e7eb;
                padding: 8px 16px;
                font-weight: 500;
                font-size: 14px;
            }
            QMenuBar::item:selected {
                background-color: #2d2f3f;
                color: #8b5cf6;
            }
            QMenu {
                background-color: #252636;
                color: #e5e7eb;
                border: 1px solid #3b3d4f;
                border-radius: 6px;
            }
            QMenu::item {
                padding: 8px 24px;
            }
            QMenu::item:selected {
                background-color: #2d2f3f;
                color: #8b5cf6;
            }
        """)

        # File menu - no emoji
        file_menu = menubar.addMenu("Fișier")

        new_action = QAction("Nou", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_document)
        file_menu.addAction(new_action)

        save_draft_action = QAction("Salvează Draft", self)
        save_draft_action.setShortcut("Ctrl+S")
        save_draft_action.triggered.connect(self.save_draft_manual)
        file_menu.addAction(save_draft_action)

        file_menu.addSeparator()

        generate_action = QAction("Generează Excel", self)
        generate_action.setShortcut("Ctrl+G")
        generate_action.triggered.connect(self.generate_work_instruction)
        file_menu.addAction(generate_action)

        file_menu.addSeparator()

        exit_action = QAction("Ieșire", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Settings menu - no emoji
        settings_menu = menubar.addMenu("Setări")

        template_action = QAction("Configurare Template", self)
        template_action.triggered.connect(self.open_settings)
        settings_menu.addAction(template_action)

        # Help menu - no emoji
        help_menu = menubar.addMenu("Ajutor")

        about_action = QAction("Despre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_content_area(self) -> QWidget:
        """Create main content area - single view"""
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # General info header (compact, one row)
        general_header = self.create_compact_general_info()
        layout.addWidget(general_header)

        # Steps area
        steps_area = self.create_steps_tab()
        layout.addWidget(steps_area, 1)

        # Action bar at bottom
        action_bar = self.create_action_bar()
        layout.addWidget(action_bar)

        return content

    def create_compact_general_info(self) -> QWidget:
        """Create compact general info header - two rows with all fields"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #252636;
                border-bottom: 1px solid #3b3d4f;
            }
        """)
        header.setFixedHeight(160)

        main_layout = QVBoxLayout(header)
        main_layout.setContentsMargins(24, 16, 24, 16)
        main_layout.setSpacing(12)

        input_style = """
            QLineEdit, QTextEdit {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                background-color: #2d2f3f;
                color: #e5e7eb;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #8b5cf6;
                padding: 7px 11px;
            }
        """

        label_style = "font-weight: 600; font-size: 12px; color: #9ca3af; margin-bottom: 4px;"

        # Row 1: Product Reference, Equipment Number, Client, Denumire
        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(16)

        # Column 1: Product Reference
        col1_layout = QVBoxLayout()
        col1_layout.setSpacing(4)
        prod_label = QLabel("Referință Produs *")
        prod_label.setStyleSheet(label_style)
        col1_layout.addWidget(prod_label)

        self.product_ref_input = QLineEdit()
        self.product_ref_input.setPlaceholderText("Ex: 90156-727/xxxx")
        self.product_ref_input.setStyleSheet(input_style)
        self.product_ref_input.textChanged.connect(self.on_general_info_changed)
        col1_layout.addWidget(self.product_ref_input)
        row1_layout.addLayout(col1_layout, 1)

        # Column 2: Equipment Number
        col2_layout = QVBoxLayout()
        col2_layout.setSpacing(4)
        eq_label = QLabel("Număr Echipament *")
        eq_label.setStyleSheet(label_style)
        col2_layout.addWidget(eq_label)

        self.equipment_input = QLineEdit()
        self.equipment_input.setPlaceholderText("Ex: 1097268")
        self.equipment_input.setStyleSheet(input_style)
        self.equipment_input.textChanged.connect(self.on_general_info_changed)
        col2_layout.addWidget(self.equipment_input)
        row1_layout.addLayout(col2_layout, 1)

        # Column 3: Client
        col3_layout = QVBoxLayout()
        col3_layout.setSpacing(4)
        client_label = QLabel("Client *")
        client_label.setStyleSheet(label_style)
        col3_layout.addWidget(client_label)

        self.client_input = QLineEdit()
        self.client_input.setPlaceholderText("Ex: Volkswagen")
        self.client_input.setStyleSheet(input_style)
        self.client_input.textChanged.connect(self.on_general_info_changed)
        col3_layout.addWidget(self.client_input)
        row1_layout.addLayout(col3_layout, 1)

        # Column 4: Denumire
        col4_layout = QVBoxLayout()
        col4_layout.setSpacing(4)
        denumire_label = QLabel("Denumire *")
        denumire_label.setStyleSheet(label_style)
        col4_layout.addWidget(denumire_label)

        self.denumire_input = QLineEdit()
        self.denumire_input.setPlaceholderText("Ex: OP10")
        self.denumire_input.setStyleSheet(input_style)
        self.denumire_input.textChanged.connect(self.on_general_info_changed)
        col4_layout.addWidget(self.denumire_input)
        row1_layout.addLayout(col4_layout, 1)

        main_layout.addLayout(row1_layout)

        # Row 2: Operation, Revizie/Data
        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(16)

        # Column 1: Operation (takes more space)
        col5_layout = QVBoxLayout()
        col5_layout.setSpacing(4)
        op_label = QLabel("Operație *")
        op_label.setStyleSheet(label_style)
        col5_layout.addWidget(op_label)

        self.operation_input = QLineEdit()
        self.operation_input.setPlaceholderText("Ex: Asamblare clema pe carcasa")
        self.operation_input.setStyleSheet(input_style)
        self.operation_input.textChanged.connect(self.on_general_info_changed)
        col5_layout.addWidget(self.operation_input)
        row2_layout.addLayout(col5_layout, 3)

        # Column 2: Revizie/Data
        col6_layout = QVBoxLayout()
        col6_layout.setSpacing(4)
        revizie_label = QLabel("Revizie/Data")
        revizie_label.setStyleSheet(label_style)
        col6_layout.addWidget(revizie_label)

        self.revizie_data_input = QLineEdit()
        self.revizie_data_input.setPlaceholderText("Ex: 00/25.09.2025")
        self.revizie_data_input.setStyleSheet(input_style)
        self.revizie_data_input.textChanged.connect(self.on_general_info_changed)
        col6_layout.addWidget(self.revizie_data_input)
        row2_layout.addLayout(col6_layout, 1)

        main_layout.addLayout(row2_layout)

        return header

    def create_general_info_tab(self) -> QWidget:
        """Create general information tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)

        # Title
        title = QLabel("Informații Generale Work Instruction")
        title.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #e5e7eb;
                padding-bottom: 10px;
                border-bottom: 3px solid #8b5cf6;
            }
        """)
        layout.addWidget(title)

        # Form
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(20)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        label_style = "font-weight: bold; font-size: 14px; color: #e5e7eb;"
        input_style = """
            QLineEdit, QTextEdit {
                border: 2px solid #3b3d4f;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                background-color: #2d2f3f;
                color: #e5e7eb;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #8b5cf6;
            }
        """

        # Product Reference
        prod_label = QLabel("Referință Produs *:")
        prod_label.setStyleSheet(label_style)
        self.product_ref_input = QLineEdit()
        self.product_ref_input.setPlaceholderText("Ex: PROD-2024-001")
        self.product_ref_input.setStyleSheet(input_style)
        self.product_ref_input.textChanged.connect(self.on_general_info_changed)
        form_layout.addRow(prod_label, self.product_ref_input)

        # Equipment Number
        eq_label = QLabel("Număr Echipament *:")
        eq_label.setStyleSheet(label_style)
        self.equipment_input = QLineEdit()
        self.equipment_input.setPlaceholderText("Ex: EQ-123")
        self.equipment_input.setStyleSheet(input_style)
        self.equipment_input.textChanged.connect(self.on_general_info_changed)
        form_layout.addRow(eq_label, self.equipment_input)

        # Operation
        op_label = QLabel("Operație *:")
        op_label.setStyleSheet(label_style)
        self.operation_input = QLineEdit()
        self.operation_input.setPlaceholderText("Ex: Asamblare componentă principală")
        self.operation_input.setStyleSheet(input_style)
        self.operation_input.textChanged.connect(self.on_general_info_changed)
        form_layout.addRow(op_label, self.operation_input)

        # Safety
        safety_label = QLabel("Măsuri de Siguranță:")
        safety_label.setStyleSheet(label_style)
        self.safety_input = QTextEdit()
        self.safety_input.setPlaceholderText("Introduceți măsurile de siguranță...")
        self.safety_input.setMaximumHeight(120)
        self.safety_input.setStyleSheet(input_style)
        self.safety_input.textChanged.connect(self.on_general_info_changed)
        form_layout.addRow(safety_label, self.safety_input)

        layout.addWidget(form_widget)
        layout.addStretch()

        return tab

    def create_steps_tab(self) -> QWidget:
        """Create steps editing tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 0, 0, 0)

        # Stacked widget for step cards
        self.step_stack = QStackedWidget()
        layout.addWidget(self.step_stack)

        # Empty state
        empty_state = self.create_empty_state()
        self.step_stack.addWidget(empty_state)

        return tab

    def create_empty_state(self) -> QWidget:
        """Create empty state widget when no steps"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Empty state icon removed - clean design

        title = QLabel("Niciun Pas Adăugat")
        title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #9ca3af;
            }
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Folosește sidebar-ul pentru a adăuga primul pas")
        subtitle.setStyleSheet("font-size: 14px; color: #6b7280;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        add_btn = QPushButton("Adaugă Primul Pas")
        add_btn.setFixedSize(200, 50)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                border-radius: 25px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
        """)
        add_btn.clicked.connect(self.add_step)
        layout.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        return widget

    # create_preview_tab removed - preview tab not needed

    def create_action_bar(self) -> QWidget:
        """Create action bar at bottom"""
        bar = QFrame()
        bar.setStyleSheet("""
            QFrame {
                background-color: #252636;
                border-top: 2px solid #3b3d4f;
            }
        """)
        bar.setFixedHeight(80)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 12, 24, 12)

        # Progress indicator
        self.progress_label = QLabel("0 pași completați")
        self.progress_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #9ca3af;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.progress_label)

        layout.addStretch()

        # Reset button
        reset_btn = QPushButton("Resetează")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                padding: 14px 28px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
        """)
        reset_btn.clicked.connect(self.reset_form)
        layout.addWidget(reset_btn)

        # Generate button
        generate_btn = QPushButton("Generează Work Instruction")
        generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                padding: 14px 32px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
        """)
        generate_btn.clicked.connect(self.generate_work_instruction)
        layout.addWidget(generate_btn)

        return bar

    def add_step(self):
        """Add a new step"""
        step = self.work_instruction.add_step()

        # Add to sidebar
        self.sidebar.add_step(step)

        # Create step card
        step_card = ModernStepCard(step, len(self.work_instruction.steps))
        step_card.step_changed.connect(self.on_step_changed)
        step_card.delete_requested.connect(lambda: self.remove_step(len(self.work_instruction.steps) - 1))
        step_card.navigate_prev.connect(self.navigate_prev_step)
        step_card.navigate_next.connect(self.navigate_next_step)

        self.step_stack.addWidget(step_card)

        # Select the new step
        self.select_step(len(self.work_instruction.steps) - 1)

        self.statusBar().showMessage(f"Pas {step.number} adăugat", 3000)
        self.update_progress()

    def remove_step(self, index: int):
        """Remove a step"""
        if 0 <= index < len(self.work_instruction.steps):
            reply = QMessageBox.question(
                self,
                "Confirmare",
                f"Sigur doriți să ștergeți Pasul {index + 1}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.work_instruction.remove_step(index)
                self.sidebar.remove_step(index)

                # Remove from stack (index + 1 because of empty state at 0)
                widget = self.step_stack.widget(index + 1)
                self.step_stack.removeWidget(widget)
                widget.deleteLater()

                self.statusBar().showMessage("Pas șters", 3000)
                self.update_progress()

    def on_step_selected(self, index: int):
        """Handle step selection from sidebar"""
        self.select_step(index)

    def select_step(self, index: int):
        """Select and display a step"""
        if 0 <= index < len(self.work_instruction.steps):
            self.current_step_index = index
            # Show step card (index + 1 because of empty state at 0)
            self.step_stack.setCurrentIndex(index + 1)

    def navigate_prev_step(self):
        """Navigate to previous step"""
        if self.current_step_index > 0:
            self.select_step(self.current_step_index - 1)
            self.sidebar.select_step(self.current_step_index)

    def navigate_next_step(self):
        """Navigate to next step"""
        if self.current_step_index < len(self.work_instruction.steps) - 1:
            self.select_step(self.current_step_index + 1)
            self.sidebar.select_step(self.current_step_index)

    def on_general_info_changed(self):
        """Handle general info changes"""
        gi = self.work_instruction.general_info
        gi.product_reference = self.product_ref_input.text()
        gi.equipment_number = self.equipment_input.text()
        gi.operation = self.operation_input.text()
        gi.client = self.client_input.text()
        gi.denumire = self.denumire_input.text()
        gi.revizie_data = self.revizie_data_input.text()

    def on_step_changed(self):
        """Handle step changes"""
        # Update sidebar if description changed
        if 0 <= self.current_step_index < len(self.work_instruction.steps):
            self.sidebar.update_step(self.current_step_index)

    def update_progress(self):
        """Update progress indicator"""
        total = len(self.work_instruction.steps)
        completed = sum(1 for step in self.work_instruction.steps if step.description.strip())
        self.progress_label.setText(f"{completed} din {total} pași completați")

    # update_preview removed - preview tab not needed

    def setup_autosave(self):
        """Setup autosave timer"""
        interval = self.config_service.get_autosave_interval()
        self.autosave_timer = QTimer(self)
        self.autosave_timer.timeout.connect(self.autosave)
        self.autosave_timer.start(interval * 1000)

    def autosave(self):
        """Autosave current work instruction"""
        if self.has_unsaved_changes():
            success = self.draft_service.save_draft(self.work_instruction, is_autosave=True)
            if success:
                save_time = datetime.now().strftime("%H:%M:%S")
                self.statusBar().showMessage(f"💾 Auto-salvat la {save_time}", 2000)

    def has_unsaved_changes(self) -> bool:
        """Check if there are unsaved changes"""
        gi = self.work_instruction.general_info
        return (
            bool(gi.product_reference or gi.equipment_number or gi.operation
                 or gi.client or gi.denumire or gi.revizie_data)
            or len(self.work_instruction.steps) > 0
        )

    def check_for_draft(self):
        """Check for autosaved draft"""
        if self.draft_service.has_autosave():
            draft_time = self.draft_service.get_autosave_time()
            dialog = DraftRecoveryDialog(draft_time, self)

            if dialog.exec() == QDialog.DialogCode.Accepted:
                draft = self.draft_service.load_autosave()
                if draft:
                    self.load_work_instruction(draft)
                    self.statusBar().showMessage("✅ Draft restaurat cu succes")
            else:
                self.draft_service.clear_autosave()

    def load_work_instruction(self, wi: WorkInstruction):
        """Load a work instruction into the UI"""
        self.work_instruction = wi

        # Load general info
        gi = wi.general_info
        self.product_ref_input.setText(gi.product_reference)
        self.equipment_input.setText(gi.equipment_number)
        self.operation_input.setText(gi.operation)
        self.client_input.setText(gi.client)
        self.denumire_input.setText(gi.denumire)
        self.revizie_data_input.setText(gi.revizie_data)

        # Load steps
        self.sidebar.set_steps(wi.steps)

        for step in wi.steps:
            step_card = ModernStepCard(step, len(wi.steps))
            step_card.step_changed.connect(self.on_step_changed)
            step_card.delete_requested.connect(lambda idx=wi.steps.index(step): self.remove_step(idx))
            step_card.navigate_prev.connect(self.navigate_prev_step)
            step_card.navigate_next.connect(self.navigate_next_step)
            self.step_stack.addWidget(step_card)

        self.update_progress()

    def save_draft_manual(self):
        """Manually save draft"""
        success = self.draft_service.save_draft(self.work_instruction, is_autosave=False)
        if success:
            QMessageBox.information(self, "Succes", "💾 Draft salvat cu succes!")
        else:
            QMessageBox.warning(self, "Eroare", "Nu s-a putut salva draft-ul")

    def generate_work_instruction(self):
        """Generate Excel work instruction"""
        # Validate
        is_valid, errors = self.work_instruction.is_valid()
        if not is_valid:
            QMessageBox.warning(
                self,
                "Eroare de validare",
                "Vă rugăm corectați următoarele erori:\n\n" + "\n".join(errors)
            )
            return

        # Check template
        if not self.config_service.get_template_path():
            QMessageBox.warning(
                self,
                "Template lipsă",
                "Vă rugăm configurați calea către template-ul Excel în Setări."
            )
            return

        # Get output path
        default_path = ExcelService.get_default_output_path(self.work_instruction)
        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "Salvează Work Instruction",
            default_path,
            "Excel Files (*.xlsx)"
        )

        if not output_path:
            return

        # Save annotated images to temp files before generation
        import tempfile
        from PyQt6.QtGui import QImage
        from pathlib import Path

        temp_image_files = []
        try:
            for i, step in enumerate(self.work_instruction.steps):
                if step.has_image():
                    # Get the step card widget (index + 1 because of empty state at 0)
                    step_card = self.step_stack.widget(i + 1)
                    if step_card and isinstance(step_card, ModernStepCard):
                        # Get annotated image from image widget
                        annotated_pixmap = step_card.image_widget.get_image()
                        if annotated_pixmap:
                            # Create temp file for annotated image
                            temp_dir = Path(output_path).parent
                            temp_img_path = str(temp_dir / f"temp_annotated_{i}.png")

                            # Save annotated image
                            annotated_pixmap.save(temp_img_path, "PNG")
                            temp_image_files.append(temp_img_path)

                            # Temporarily update step's image path to annotated version
                            step._original_image_path = step.image_path
                            step.image_path = temp_img_path

            # Generate
            success, message = self.excel_service.generate(self.work_instruction, output_path)

        finally:
            # Restore original image paths
            for step in self.work_instruction.steps:
                if hasattr(step, '_original_image_path'):
                    step.image_path = step._original_image_path
                    del step._original_image_path

            # Clean up temp files
            for temp_file in temp_image_files:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except Exception as e:
                    print(f"Warning: Could not delete temp file {temp_file}: {e}")

        if success:
            reply = QMessageBox.question(
                self,
                "Succes",
                message + "\n\nDoriți să deschideți fișierul?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                os.startfile(output_path)

            self.draft_service.clear_autosave()

            reply = QMessageBox.question(
                self,
                "Începe altul?",
                "Doriți să începeți un nou Work Instruction?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.new_document()
        else:
            QMessageBox.critical(self, "Eroare", message)

    def reset_form(self):
        """Reset the form"""
        reply = QMessageBox.question(
            self,
            "Confirmare",
            "Sigur doriți să resetați formularul? Toate datele nesalvate vor fi pierdute.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.new_document()

    def new_document(self):
        """Start a new work instruction"""
        # Clear UI
        self.product_ref_input.clear()
        self.equipment_input.clear()
        self.operation_input.clear()
        self.client_input.clear()
        self.denumire_input.clear()
        self.revizie_data_input.clear()

        # Clear steps
        while self.step_stack.count() > 1:
            widget = self.step_stack.widget(1)
            self.step_stack.removeWidget(widget)
            widget.deleteLater()

        # Reset sidebar
        self.sidebar.set_steps([])

        # Create new work instruction
        self.work_instruction = WorkInstruction()
        self.current_step_index = -1

        self.update_progress()
        self.statusBar().showMessage("📄 Document nou creat")

    def open_settings(self):
        """Open settings dialog"""
        dialog = SettingsDialog(self.config_service, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.excel_service.set_template_path(self.config_service.get_template_path())
            self.statusBar().showMessage("⚙ Setări actualizate")

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "Despre",
            "Work Instructions Generator v2.0 - Modern UI\n\n"
            "Aplicație modernă pentru generarea de instrucțiuni de lucru\n"
            "în format Excel cu imagini, adnotări și măsuri de siguranță.\n\n"
            "Caracteristici:\n"
            "• Interface modernă cu sidebar navigation\n"
            "• Instrument de adnotare imagini\n"
            "• Autosave și draft recovery\n"
            "• Generare dinamică Excel cu imagini embedded\n\n"
            "Dezvoltat cu PyQt6 și Python."
        )

    def closeEvent(self, event):
        """Handle window close event"""
        if self.has_unsaved_changes():
            reply = QMessageBox.question(
                self,
                "Ieșire",
                "Aveți modificări nesalvate. Doriți să salvați un draft?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No |
                QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.draft_service.save_draft(self.work_instruction, is_autosave=True)
                event.accept()
            elif reply == QMessageBox.StandardButton.No:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
