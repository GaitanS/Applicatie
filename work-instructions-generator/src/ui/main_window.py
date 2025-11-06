"""Main application window"""
import os
from datetime import datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QTextEdit, QScrollArea, QGroupBox, QFileDialog,
    QMessageBox, QDialog, QFormLayout, QSpinBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction

from ..models.work_instruction import WorkInstruction
from ..services.excel_service import ExcelService
from ..services.draft_service import DraftService
from ..services.config_service import ConfigService
from .step_widget import StepWidget
from .dialogs import DraftRecoveryDialog, SettingsDialog


class MainWindow(QMainWindow):
    """Main application window for Work Instructions Generator"""

    def __init__(self):
        super().__init__()
        self.work_instruction = WorkInstruction()
        self.config_service = ConfigService()
        self.draft_service = DraftService()
        self.excel_service = ExcelService(self.config_service.get_template_path())

        self.step_widgets = []
        self.autosave_timer = None

        self.init_ui()
        self.setup_autosave()
        self.check_for_draft()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Generator Work Instructions - v1.0")
        self.setGeometry(100, 100, 1400, 900)

        # Create menu bar
        self.create_menu_bar()

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)

        # Header
        header = self.create_header()
        main_layout.addWidget(header)

        # General Info Section
        general_info = self.create_general_info_section()
        main_layout.addWidget(general_info)

        # Steps Section
        steps_section = self.create_steps_section()
        main_layout.addWidget(steps_section, 1)  # Stretch factor

        # Action Buttons
        actions = self.create_action_buttons()
        main_layout.addWidget(actions)

        # Status bar
        self.statusBar().showMessage("Pregătit")

    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()

        # File menu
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

        exit_action = QAction("Ieșire", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Settings menu
        settings_menu = menubar.addMenu("Setări")

        template_action = QAction("Configurare Template", self)
        template_action.triggered.connect(self.open_settings)
        settings_menu.addAction(template_action)

        # Help menu
        help_menu = menubar.addMenu("Ajutor")

        about_action = QAction("Despre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_header(self) -> QWidget:
        """Create header section"""
        header = QWidget()
        layout = QHBoxLayout(header)

        title = QLabel("Generator Work Instructions")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1976D2;")
        layout.addWidget(title)

        layout.addStretch()

        version_label = QLabel("Versiune 1.0")
        version_label.setStyleSheet("color: #666;")
        layout.addWidget(version_label)

        return header

    def create_general_info_section(self) -> QGroupBox:
        """Create general information section"""
        group = QGroupBox("Informații Generale")
        group.setStyleSheet("QGroupBox { font-weight: bold; }")
        layout = QFormLayout(group)

        self.product_ref_input = QLineEdit()
        self.product_ref_input.setPlaceholderText("Ex: PROD-2024-001")
        self.product_ref_input.textChanged.connect(self.on_general_info_changed)
        layout.addRow("Referință Produs *:", self.product_ref_input)

        self.equipment_input = QLineEdit()
        self.equipment_input.setPlaceholderText("Ex: EQ-123")
        self.equipment_input.textChanged.connect(self.on_general_info_changed)
        layout.addRow("Număr Echipament *:", self.equipment_input)

        self.operation_input = QLineEdit()
        self.operation_input.setPlaceholderText("Ex: Asamblare componentă principală")
        self.operation_input.textChanged.connect(self.on_general_info_changed)
        layout.addRow("Operație *:", self.operation_input)

        self.safety_input = QTextEdit()
        self.safety_input.setPlaceholderText("Introduceți măsurile de siguranță...")
        self.safety_input.setMaximumHeight(80)
        self.safety_input.textChanged.connect(self.on_general_info_changed)
        layout.addRow("Siguranță:", self.safety_input)

        return group

    def create_steps_section(self) -> QGroupBox:
        """Create steps section with scroll area"""
        group = QGroupBox("Pași de Lucru")
        group.setStyleSheet("QGroupBox { font-weight: bold; }")
        layout = QVBoxLayout(group)

        # Add step button
        add_step_btn = QPushButton("➕ Adaugă Pas")
        add_step_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
        """)
        add_step_btn.clicked.connect(self.add_step)
        layout.addWidget(add_step_btn)

        # Scroll area for steps
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        self.steps_container = QWidget()
        self.steps_layout = QVBoxLayout(self.steps_container)
        self.steps_layout.addStretch()

        scroll.setWidget(self.steps_container)
        layout.addWidget(scroll)

        return group

    def create_action_buttons(self) -> QWidget:
        """Create action buttons section"""
        widget = QWidget()
        layout = QHBoxLayout(widget)

        preview_btn = QPushButton("👁 Previzualizare")
        preview_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        preview_btn.clicked.connect(self.show_preview)
        layout.addWidget(preview_btn)

        layout.addStretch()

        reset_btn = QPushButton("🔄 Resetează")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #F57C00;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        reset_btn.clicked.connect(self.reset_form)
        layout.addWidget(reset_btn)

        generate_btn = QPushButton("✅ Generează Work Instruction")
        generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #388E3C;
                color: white;
                padding: 10px 20px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #2E7D32;
            }
        """)
        generate_btn.clicked.connect(self.generate_work_instruction)
        layout.addWidget(generate_btn)

        return widget

    def add_step(self):
        """Add a new step widget"""
        step = self.work_instruction.add_step()
        step_widget = StepWidget(step, len(self.step_widgets))
        step_widget.changed.connect(self.on_step_changed)
        step_widget.delete_requested.connect(self.remove_step)
        step_widget.move_up_requested.connect(self.move_step_up)
        step_widget.move_down_requested.connect(self.move_step_down)

        self.step_widgets.append(step_widget)
        self.steps_layout.insertWidget(len(self.step_widgets) - 1, step_widget)

        self.statusBar().showMessage(f"Pas {step.number} adăugat")

    def remove_step(self, index: int):
        """Remove a step widget"""
        if 0 <= index < len(self.step_widgets):
            widget = self.step_widgets.pop(index)
            self.steps_layout.removeWidget(widget)
            widget.deleteLater()

            self.work_instruction.remove_step(index)
            self.renumber_step_widgets()
            self.statusBar().showMessage(f"Pas șters")

    def move_step_up(self, index: int):
        """Move step up in the list"""
        if index > 0:
            self.work_instruction.move_step(index, index - 1)
            self.step_widgets[index], self.step_widgets[index - 1] = \
                self.step_widgets[index - 1], self.step_widgets[index]
            self.renumber_step_widgets()
            self.refresh_step_widgets()

    def move_step_down(self, index: int):
        """Move step down in the list"""
        if index < len(self.step_widgets) - 1:
            self.work_instruction.move_step(index, index + 1)
            self.step_widgets[index], self.step_widgets[index + 1] = \
                self.step_widgets[index + 1], self.step_widgets[index]
            self.renumber_step_widgets()
            self.refresh_step_widgets()

    def renumber_step_widgets(self):
        """Renumber all step widgets"""
        for i, widget in enumerate(self.step_widgets):
            widget.set_step_number(i + 1)
            widget.index = i

    def refresh_step_widgets(self):
        """Refresh the display order of step widgets"""
        for widget in self.step_widgets:
            self.steps_layout.removeWidget(widget)
        for widget in self.step_widgets:
            self.steps_layout.insertWidget(self.step_widgets.index(widget), widget)

    def on_general_info_changed(self):
        """Handle general info changes"""
        gi = self.work_instruction.general_info
        gi.product_reference = self.product_ref_input.text()
        gi.equipment_number = self.equipment_input.text()
        gi.operation = self.operation_input.text()
        gi.safety = self.safety_input.toPlainText()

    def on_step_changed(self):
        """Handle step changes"""
        # Autosave will handle this
        pass

    def setup_autosave(self):
        """Setup autosave timer"""
        interval = self.config_service.get_autosave_interval()
        self.autosave_timer = QTimer(self)
        self.autosave_timer.timeout.connect(self.autosave)
        self.autosave_timer.start(interval * 1000)  # Convert to milliseconds

    def autosave(self):
        """Autosave current work instruction"""
        if self.has_unsaved_changes():
            success = self.draft_service.save_draft(self.work_instruction, is_autosave=True)
            if success:
                save_time = datetime.now().strftime("%H:%M:%S")
                self.statusBar().showMessage(f"Auto-salvat la {save_time}", 3000)

    def has_unsaved_changes(self) -> bool:
        """Check if there are unsaved changes"""
        gi = self.work_instruction.general_info
        return (
            bool(gi.product_reference or gi.equipment_number or gi.operation or gi.safety)
            or len(self.work_instruction.steps) > 0
        )

    def check_for_draft(self):
        """Check if there's an autosaved draft and offer to restore"""
        if self.draft_service.has_autosave():
            draft_time = self.draft_service.get_autosave_time()
            dialog = DraftRecoveryDialog(draft_time, self)

            if dialog.exec() == QDialog.DialogCode.Accepted:
                draft = self.draft_service.load_autosave()
                if draft:
                    self.load_work_instruction(draft)
                    self.statusBar().showMessage("Draft restaurat cu succes")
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
        self.safety_input.setPlainText(gi.safety)

        # Clear existing steps
        for widget in self.step_widgets:
            self.steps_layout.removeWidget(widget)
            widget.deleteLater()
        self.step_widgets.clear()

        # Load steps
        for step in wi.steps:
            step_widget = StepWidget(step, len(self.step_widgets))
            step_widget.changed.connect(self.on_step_changed)
            step_widget.delete_requested.connect(self.remove_step)
            step_widget.move_up_requested.connect(self.move_step_up)
            step_widget.move_down_requested.connect(self.move_step_down)

            self.step_widgets.append(step_widget)
            self.steps_layout.insertWidget(len(self.step_widgets) - 1, step_widget)

    def save_draft_manual(self):
        """Manually save draft"""
        success = self.draft_service.save_draft(self.work_instruction, is_autosave=False)
        if success:
            QMessageBox.information(self, "Succes", "Draft salvat cu succes!")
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

        # Generate
        success, message = self.excel_service.generate(self.work_instruction, output_path)

        if success:
            reply = QMessageBox.question(
                self,
                "Succes",
                message + "\n\nDoriți să deschideți fișierul?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                os.startfile(output_path)

            # Clear autosave
            self.draft_service.clear_autosave()

            # Ask if user wants to start new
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

    def show_preview(self):
        """Show preview of current work instruction"""
        is_valid, errors = self.work_instruction.is_valid()

        preview_text = "=== PREVIZUALIZARE WORK INSTRUCTION ===\n\n"

        # General info
        gi = self.work_instruction.general_info
        preview_text += "INFORMAȚII GENERALE:\n"
        preview_text += f"  Referință Produs: {gi.product_reference}\n"
        preview_text += f"  Număr Echipament: {gi.equipment_number}\n"
        preview_text += f"  Operație: {gi.operation}\n"
        preview_text += f"  Siguranță: {gi.safety}\n\n"

        # Steps
        preview_text += f"PAȘI ({len(self.work_instruction.steps)}):\n"
        for step in self.work_instruction.steps:
            preview_text += f"\n  Pas {step.number}:\n"
            preview_text += f"    Descriere: {step.description}\n"
            if step.has_image():
                preview_text += f"    Imagine: {step.image_path}\n"
            if step.notes:
                preview_text += f"    Note: {step.notes}\n"

        # Validation
        if not is_valid:
            preview_text += "\n\n⚠️ ERORI DE VALIDARE:\n"
            for error in errors:
                preview_text += f"  • {error}\n"

        QMessageBox.information(self, "Previzualizare", preview_text)

    def reset_form(self):
        """Reset the form to empty state"""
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
        self.safety_input.clear()

        # Clear steps
        for widget in self.step_widgets:
            self.steps_layout.removeWidget(widget)
            widget.deleteLater()
        self.step_widgets.clear()

        # Create new work instruction
        self.work_instruction = WorkInstruction()

        self.statusBar().showMessage("Document nou creat")

    def open_settings(self):
        """Open settings dialog"""
        dialog = SettingsDialog(self.config_service, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Update Excel service with new template path
            self.excel_service.set_template_path(self.config_service.get_template_path())
            self.statusBar().showMessage("Setări actualizate")

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "Despre",
            "Generator Work Instructions v1.0\n\n"
            "Aplicație pentru generarea de instrucțiuni de lucru\n"
            "în format Excel cu imagini și măsuri de siguranță.\n\n"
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
