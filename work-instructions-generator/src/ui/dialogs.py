"""Dialog windows for the application"""
from datetime import datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QLineEdit, QFormLayout, QSpinBox
)
from PyQt6.QtCore import Qt

from ..services.config_service import ConfigService


class DraftRecoveryDialog(QDialog):
    """Dialog for recovering autosaved drafts"""

    def __init__(self, draft_time: Optional[datetime], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Recuperare Draft")
        self.setModal(True)
        self.init_ui(draft_time)

    def init_ui(self, draft_time: Optional[datetime]):
        """Initialize the UI"""
        layout = QVBoxLayout(self)

        # Message
        message = QLabel(
            "S-a găsit un draft auto-salvat.\n"
            f"Ultima salvare: {draft_time.strftime('%d.%m.%Y %H:%M:%S')}\n\n"
            "Doriți să recuperați acest draft?"
        )
        message.setStyleSheet("font-size: 14px;")
        layout.addWidget(message)

        # Buttons
        button_layout = QHBoxLayout()

        discard_btn = QPushButton("Renunță")
        discard_btn.setStyleSheet("""
            QPushButton {
                background-color: #F44336;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                min-width: 100px;
            }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        discard_btn.clicked.connect(self.reject)
        button_layout.addWidget(discard_btn)

        button_layout.addStretch()

        recover_btn = QPushButton("Recuperează")
        recover_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                min-width: 100px;
            }
            QPushButton:hover { background-color: #45A049; }
        """)
        recover_btn.clicked.connect(self.accept)
        button_layout.addWidget(recover_btn)

        layout.addLayout(button_layout)

        self.setMinimumWidth(400)


class SettingsDialog(QDialog):
    """Dialog for application settings"""

    def __init__(self, config_service: ConfigService, parent=None):
        super().__init__(parent)
        self.config_service = config_service
        self.setWindowTitle("Setări")
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)

        form = QFormLayout()

        # Template path
        template_layout = QHBoxLayout()

        self.template_input = QLineEdit()
        current_template = self.config_service.get_template_path()
        if current_template:
            self.template_input.setText(current_template)
        self.template_input.setPlaceholderText("Selectați fișierul template Excel...")
        template_layout.addWidget(self.template_input)

        browse_btn = QPushButton("Răsfoire...")
        browse_btn.clicked.connect(self.browse_template)
        template_layout.addWidget(browse_btn)

        form.addRow("Template Excel:", template_layout)

        # Autosave interval
        self.autosave_spin = QSpinBox()
        self.autosave_spin.setRange(10, 300)
        self.autosave_spin.setValue(self.config_service.get_autosave_interval())
        self.autosave_spin.setSuffix(" secunde")
        form.addRow("Interval Auto-salvare:", self.autosave_spin)

        layout.addLayout(form)

        # Info text
        info = QLabel(
            "\nTemplate-ul Excel trebuie să conțină celulele predefinite:\n"
            "B2: Referință Produs\n"
            "B3: Număr Echipament\n"
            "B4: Operație\n"
            "B5: Siguranță\n"
            "B6: Data\n"
            "B7: Versiune\n"
            "A10+: Pași (Nr, Descriere, Note, Imagine)"
        )
        info.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(info)

        # Buttons
        button_layout = QHBoxLayout()

        cancel_btn = QPushButton("Anulează")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        button_layout.addStretch()

        save_btn = QPushButton("Salvează")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                min-width: 100px;
            }
            QPushButton:hover { background-color: #45A049; }
        """)
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        self.setMinimumWidth(600)

    def browse_template(self):
        """Browse for template file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Selectează Template Excel",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if file_path:
            self.template_input.setText(file_path)

    def save_settings(self):
        """Save settings and close"""
        template_path = self.template_input.text()
        autosave_interval = self.autosave_spin.value()

        if template_path:
            self.config_service.set_template_path(template_path)

        self.config_service.set_autosave_interval(autosave_interval)

        self.accept()
