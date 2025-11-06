"""Step widget for displaying and editing individual steps"""
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTextEdit, QFileDialog, QGroupBox, QSizePolicy, QComboBox
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPixmap

from ..models.work_instruction import Step


class StepWidget(QWidget):
    """Widget for editing a single step"""

    changed = pyqtSignal()
    delete_requested = pyqtSignal(int)
    move_up_requested = pyqtSignal(int)
    move_down_requested = pyqtSignal(int)

    def __init__(self, step: Step, index: int, parent=None):
        super().__init__(parent)
        self.step = step
        self.index = index
        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        # Main container
        group = QGroupBox(f"Pas {self.step.number}")
        group.setStyleSheet("""
            QGroupBox {
                background-color: #f5f5f5;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 10px;
                padding: 10px;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)
        layout.addWidget(group)

        group_layout = QVBoxLayout(group)

        # Top row: number and controls
        top_row = QHBoxLayout()

        step_label = QLabel(f"<b>Pas {self.step.number}</b>")
        step_label.setStyleSheet("font-size: 16px; color: #1976D2;")
        top_row.addWidget(step_label)

        top_row.addStretch()

        # Move buttons
        move_up_btn = QPushButton("↑")
        move_up_btn.setFixedSize(30, 30)
        move_up_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1976D2; }
        """)
        move_up_btn.clicked.connect(lambda: self.move_up_requested.emit(self.index))
        top_row.addWidget(move_up_btn)

        move_down_btn = QPushButton("↓")
        move_down_btn.setFixedSize(30, 30)
        move_down_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1976D2; }
        """)
        move_down_btn.clicked.connect(lambda: self.move_down_requested.emit(self.index))
        top_row.addWidget(move_down_btn)

        # Delete button
        delete_btn = QPushButton("🗑")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #F44336;
                color: white;
                border-radius: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.index))
        top_row.addWidget(delete_btn)

        group_layout.addLayout(top_row)

        # Content row
        content_row = QHBoxLayout()

        # Left side: text content
        left_side = QVBoxLayout()

        desc_label = QLabel("Descriere *:")
        desc_label.setStyleSheet("font-weight: bold;")
        left_side.addWidget(desc_label)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descrieți pasul în detaliu...")
        self.description_input.setMaximumHeight(100)
        self.description_input.setMinimumHeight(80)
        self.description_input.setText(self.step.description)
        self.description_input.textChanged.connect(self.on_description_changed)
        left_side.addWidget(self.description_input)

        notes_label = QLabel("Note:")
        notes_label.setStyleSheet("font-weight: bold;")
        left_side.addWidget(notes_label)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Note suplimentare (opțional)...")
        self.notes_input.setMaximumHeight(60)
        self.notes_input.setMinimumHeight(50)
        self.notes_input.setText(self.step.notes)
        self.notes_input.textChanged.connect(self.on_notes_changed)
        left_side.addWidget(self.notes_input)

        # Add effect dropdown
        effect_label = QLabel("Efectul neconformității:")
        effect_label.setStyleSheet("font-weight: bold;")
        left_side.addWidget(effect_label)

        self.effect_combo = QComboBox()
        self.effect_combo.addItems([
            "Urmatorul proces este afectat",
            "Asamblarea finala si clientul sunt afectati",
            "Performanta produsului este afectata",
            "Operatorul se poate rani"
        ])

        # Set current value if exists, otherwise default to first option
        if self.step.effect:
            index = self.effect_combo.findText(self.step.effect)
            if index >= 0:
                self.effect_combo.setCurrentIndex(index)
            else:
                # Default to first option if effect not found
                self.effect_combo.setCurrentIndex(0)
                self.step.effect = self.effect_combo.currentText()
        else:
            # Default to first option for new steps
            self.effect_combo.setCurrentIndex(0)
            self.step.effect = self.effect_combo.currentText()

        self.effect_combo.currentTextChanged.connect(self.on_effect_changed)
        left_side.addWidget(self.effect_combo)

        content_row.addLayout(left_side, 2)

        # Right side: image
        right_side = QVBoxLayout()

        image_label = QLabel("Imagine:")
        image_label.setStyleSheet("font-weight: bold;")
        right_side.addWidget(image_label)

        # Image preview
        self.image_preview = QLabel("Fără imagine")
        self.image_preview.setFixedSize(200, 200)
        self.image_preview.setStyleSheet("""
            QLabel {
                border: 2px dashed #ccc;
                border-radius: 4px;
                background-color: white;
                qproperty-alignment: AlignCenter;
            }
        """)
        self.image_preview.setScaledContents(False)
        right_side.addWidget(self.image_preview)

        if self.step.has_image() and os.path.exists(self.step.image_path):
            self.load_image_preview(self.step.image_path)

        # Image buttons
        image_buttons = QHBoxLayout()

        select_image_btn = QPushButton("📁 Selectează")
        select_image_btn.clicked.connect(self.select_image)
        image_buttons.addWidget(select_image_btn)

        remove_image_btn = QPushButton("✖ Șterge")
        remove_image_btn.clicked.connect(self.remove_image)
        image_buttons.addWidget(remove_image_btn)

        right_side.addLayout(image_buttons)

        content_row.addLayout(right_side, 1)

        group_layout.addLayout(content_row)

    def set_step_number(self, number: int):
        """Update the step number display"""
        self.step.number = number
        # Update the label text - need to access the group box
        group = self.findChild(QGroupBox)
        if group:
            group.setTitle(f"Pas {number}")

    def on_description_changed(self):
        """Handle description text change"""
        self.step.description = self.description_input.toPlainText()
        self.changed.emit()

    def on_notes_changed(self):
        """Handle notes text change"""
        self.step.notes = self.notes_input.toPlainText()
        self.changed.emit()

    def on_effect_changed(self, text: str):
        """Handle effect dropdown change"""
        self.step.effect = text
        self.changed.emit()

    def select_image(self):
        """Open file dialog to select image"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Selectează Imagine",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            self.step.image_path = file_path
            self.load_image_preview(file_path)
            self.changed.emit()

    def remove_image(self):
        """Remove the current image"""
        self.step.image_path = None
        self.image_preview.clear()
        self.image_preview.setText("Fără imagine")
        self.changed.emit()

    def load_image_preview(self, file_path: str):
        """Load and display image preview"""
        if os.path.exists(file_path):
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.image_preview.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_preview.setPixmap(scaled_pixmap)
