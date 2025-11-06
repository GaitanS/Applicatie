"""Modern step card widget - Clean minimal design"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QComboBox, QFrame, QSizePolicy, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer
from PyQt6.QtGui import QFont
import qtawesome as qta
from ..models.work_instruction import Step
from .image_annotation_widget import ImageAnnotationWidget


class ModernStepCard(QWidget):
    """Modern card widget - Clean redesign"""

    step_changed = pyqtSignal()
    delete_requested = pyqtSignal()
    navigate_prev = pyqtSignal()
    navigate_next = pyqtSignal()

    def __init__(self, step: Step, total_steps: int, parent=None):
        super().__init__(parent)
        self.step = step
        self.total_steps = total_steps

        # Debounce timer for text changes (reduces lag)
        self.change_timer = QTimer()
        self.change_timer.setSingleShot(True)
        self.change_timer.setInterval(300)  # 300ms delay
        self.change_timer.timeout.connect(self.emit_step_changed)

        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # NO HEADER - eliminat complet!

        # Main content area with RESIZABLE vertical splitter - SMOOTH
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setHandleWidth(8)  # Larger handle for better grab
        splitter.setChildrenCollapsible(False)  # Don't allow collapse
        splitter.setStyleSheet("""
            QSplitter {
                background-color: transparent;
            }
            QSplitter::handle {
                background-color: #3b3d4f;
                margin: 0px;
                height: 8px;
            }
            QSplitter::handle:hover {
                background-color: #8b5cf6;
            }
            QSplitter::handle:pressed {
                background-color: #7c3aed;
            }
        """)

        # Top: Image annotation (resizable)
        top_panel = self.create_image_panel()
        splitter.addWidget(top_panel)

        # Bottom: 3 columns for step details (resizable)
        bottom_panel = self.create_details_panel_3columns()
        splitter.addWidget(bottom_panel)

        # Set initial sizes (60% image, 40% fields)
        splitter.setSizes([600, 400])

        # Set stretch factors for smooth resizing
        splitter.setStretchFactor(0, 3)  # Image gets 60%
        splitter.setStretchFactor(1, 2)  # Fields get 40%

        # Add splitter directly with margins
        layout.addSpacing(24)

        # Horizontal wrapper for left/right margins
        h_layout = QHBoxLayout()
        h_layout.addSpacing(24)
        h_layout.addWidget(splitter, 1)
        h_layout.addSpacing(24)

        layout.addLayout(h_layout, 1)
        layout.addSpacing(24)

        # Action buttons - REMOVED, delete e in sidebar acum
        # actions = self.create_action_buttons()
        # layout.addWidget(actions)

    def create_navigation_header(self) -> QWidget:
        """Create navigation header - CLEAN DESIGN"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 1px solid #e2e8f0;
            }
        """)
        header.setFixedHeight(64)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 12, 24, 12)

        # Previous button - minimal icon
        prev_btn = QPushButton()
        prev_icon = qta.icon('fa5s.chevron-left', color='#64748b')
        prev_btn.setIcon(prev_icon)
        prev_btn.setIconSize(QSize(16, 16))
        prev_btn.setFixedSize(40, 40)
        prev_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #f8fafc;
                border-color: #0e87cc;
            }
            QPushButton:disabled {
                opacity: 0.4;
            }
        """)
        prev_btn.clicked.connect(self.navigate_prev.emit)
        layout.addWidget(prev_btn)

        # Step info - minimal text
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        step_title = QLabel(f"Pas {self.step.number} / {self.total_steps}")
        step_title.setStyleSheet("""
            QLabel {
                color: #0f172a;
                font-size: 16px;
                font-weight: 600;
            }
        """)
        info_layout.addWidget(step_title)

        # Truncate description properly
        desc_text = self.step.description[:60] if self.step.description else "Fără descriere"
        if len(self.step.description) > 60:
            desc_text += "..."

        step_subtitle = QLabel(desc_text)
        step_subtitle.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-size: 13px;
            }
        """)
        info_layout.addWidget(step_subtitle)

        layout.addLayout(info_layout, 1)

        # Next button - minimal icon
        next_btn = QPushButton()
        next_icon = qta.icon('fa5s.chevron-right', color='#64748b')
        next_btn.setIcon(next_icon)
        next_btn.setIconSize(QSize(16, 16))
        next_btn.setFixedSize(40, 40)
        next_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #f8fafc;
                border-color: #0e87cc;
            }
            QPushButton:disabled {
                opacity: 0.4;
            }
        """)
        next_btn.clicked.connect(self.navigate_next.emit)
        layout.addWidget(next_btn)

        return header

    def create_image_panel(self) -> QWidget:
        """Create image annotation panel - CLEAN"""
        panel = QFrame()
        panel.setMinimumHeight(300)  # Minimum height for smooth resize
        panel.setStyleSheet("""
            QFrame {
                background-color: #2d2f3f;
                border: 1px solid #3b3d4f;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title - clean, no emoji
        title_layout = QHBoxLayout()
        title_icon = QLabel()
        title_icon.setPixmap(qta.icon('fa5s.image', color='#8b5cf6').pixmap(QSize(18, 18)))
        title_layout.addWidget(title_icon)

        title = QLabel("Imagine Pas")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #e5e7eb;
            }
        """)
        title_layout.addWidget(title)
        title_layout.addStretch()

        layout.addLayout(title_layout)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #3b3d4f; max-height: 1px;")
        layout.addWidget(separator)

        layout.addSpacing(12)

        # Image annotation widget
        self.image_widget = ImageAnnotationWidget()
        self.image_widget.image_changed.connect(self.on_image_annotation_changed)

        if self.step.has_image():
            self.image_widget.set_image(self.step.image_path)

        layout.addWidget(self.image_widget, 1)

        # Image controls - clean buttons
        controls = QHBoxLayout()
        controls.setSpacing(8)

        select_btn = QPushButton()
        select_icon = qta.icon('fa5s.folder-open', color='white')
        select_btn.setIcon(select_icon)
        select_btn.setIconSize(QSize(14, 14))
        select_btn.setText("  Selectează Imagine")
        select_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                padding: 10px 16px;
                border-radius: 6px;
                font-weight: 500;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
        """)
        select_btn.clicked.connect(self.select_image)
        controls.addWidget(select_btn)

        remove_btn = QPushButton()
        remove_icon = qta.icon('fa5s.trash', color='#ef4444')
        remove_btn.setIcon(remove_icon)
        remove_btn.setIconSize(QSize(14, 14))
        remove_btn.setText("  Șterge")
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2f3f;
                color: #9ca3af;
                border: 1px solid #3b3d4f;
                padding: 10px 16px;
                border-radius: 6px;
                font-weight: 500;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: rgba(239, 68, 68, 0.2);
                border-color: #ef4444;
                color: #ef4444;
            }
        """)
        remove_btn.clicked.connect(self.remove_image)
        controls.addWidget(remove_btn)

        controls.addStretch()
        layout.addLayout(controls)

        return panel

    def create_details_panel_3columns(self) -> QWidget:
        """Create step details panel - 3 COLUMNS LAYOUT"""
        container = QWidget()
        container.setMinimumHeight(200)  # Minimum height for smooth resize
        main_layout = QHBoxLayout(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)

        # Column 1: PAȘII PRINCIPALI
        col1 = self.create_field_column(
            "PAȘII PRINCIPALI (CE FACEM?) *",
            "Ex: Montează componenta pe suport...",
            is_description=True
        )
        main_layout.addWidget(col1, 1)

        # Column 2: PUNCTE CHEIE
        col2 = self.create_field_column(
            "PUNCTE CHEIE (CUM FACEM?) *",
            "Ex: Asigură-te că suprafața este curată...",
            is_key_points=True
        )
        main_layout.addWidget(col2, 1)

        # Column 3: EFECTUL NECONFORMITĂȚII
        col3 = self.create_effect_column()
        main_layout.addWidget(col3, 1)

        return container

    def create_field_column(self, label_text: str, placeholder: str, is_description=False, is_key_points=False) -> QWidget:
        """Create a single field column with label and text input"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #2d2f3f;
                border: 1px solid #3b3d4f;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Label
        label = QLabel(label_text)
        label.setStyleSheet("font-weight: 600; font-size: 13px; color: #e5e7eb;")
        label.setWordWrap(True)
        layout.addWidget(label)

        # Text input
        text_input = QTextEdit()
        text_input.setPlaceholderText(placeholder)
        text_input.setTabChangesFocus(True)
        text_input.setStyleSheet("""
            QTextEdit {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                background-color: #1e1f2e;
                color: #e5e7eb;
            }
            QTextEdit:focus {
                border: 2px solid #8b5cf6;
                padding: 11px;
            }
        """)

        if is_description:
            self.description_input = text_input
            text_input.setText(self.step.description)
            text_input.textChanged.connect(self.on_description_changed)
        elif is_key_points:
            self.key_points_input = text_input
            text_input.setText(self.step.key_points)
            text_input.textChanged.connect(self.on_key_points_changed)

        layout.addWidget(text_input, 1)

        return panel

    def create_effect_column(self) -> QWidget:
        """Create effect dropdown column"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #2d2f3f;
                border: 1px solid #3b3d4f;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Label
        label = QLabel("EFECTUL NECONFORMITĂȚII *")
        label.setStyleSheet("font-weight: 600; font-size: 13px; color: #e5e7eb;")
        label.setWordWrap(True)
        layout.addWidget(label)

        # Combobox
        self.effect_combo = QComboBox()
        self.effect_combo.addItems([
            "Urmatorul proces este afectat",
            "Asamblarea finala si clientul sunt afectati",
            "Performanta produsului este afectata",
            "Operatorul se poate rani"
        ])
        self.effect_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 10px 12px;
                font-size: 14px;
                background-color: #1e1f2e;
                color: #e5e7eb;
            }
            QComboBox:focus {
                border: 2px solid #8b5cf6;
                padding: 9px 11px;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #9ca3af;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #3b3d4f;
                background-color: #252636;
                color: #e5e7eb;
                selection-background-color: #2d2f3f;
                selection-color: #e5e7eb;
            }
        """)

        # Set current value
        if self.step.effect:
            index = self.effect_combo.findText(self.step.effect)
            if index >= 0:
                self.effect_combo.setCurrentIndex(index)
            else:
                self.effect_combo.setCurrentIndex(0)
                self.step.effect = self.effect_combo.currentText()
        else:
            self.effect_combo.setCurrentIndex(0)
            self.step.effect = self.effect_combo.currentText()

        self.effect_combo.currentTextChanged.connect(self.on_effect_changed)
        layout.addWidget(self.effect_combo)

        layout.addStretch()

        return panel

    def create_details_panel(self) -> QWidget:
        """Create step details panel - WITH 3 SEPARATE FIELDS"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #2d2f3f;
                border: 1px solid #3b3d4f;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Title - clean, no emoji
        title_layout = QHBoxLayout()
        title_icon = QLabel()
        title_icon.setPixmap(qta.icon('fa5s.edit', color='#8b5cf6').pixmap(QSize(18, 18)))
        title_layout.addWidget(title_icon)

        title = QLabel("Detalii Pas")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #e5e7eb;
            }
        """)
        title_layout.addWidget(title)
        title_layout.addStretch()

        layout.addLayout(title_layout)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #3b3d4f; max-height: 1px;")
        layout.addWidget(separator)

        # 1. PAȘII PRINCIPALI (CE FACEM?)
        desc_label = QLabel("PAȘII PRINCIPALI (CE FACEM?) *")
        desc_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #e5e7eb;")
        layout.addWidget(desc_label)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Ex: Montează componenta pe suport...")
        self.description_input.setText(self.step.description)
        self.description_input.setTabChangesFocus(True)  # Tab moves to next field
        self.description_input.setStyleSheet("""
            QTextEdit {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                background-color: #1e1f2e;
                color: #e5e7eb;
            }
            QTextEdit:focus {
                border: 2px solid #8b5cf6;
                padding: 11px;
            }
        """)
        self.description_input.setMinimumHeight(70)
        self.description_input.textChanged.connect(self.on_description_changed)
        layout.addWidget(self.description_input)

        # 2. PUNCTE CHEIE (CUM FACEM?)
        key_points_label = QLabel("PUNCTE CHEIE (CUM FACEM?) *")
        key_points_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #e5e7eb;")
        layout.addWidget(key_points_label)

        self.key_points_input = QTextEdit()
        self.key_points_input.setPlaceholderText("Ex: Asigură-te că suprafața este curată...")
        self.key_points_input.setText(self.step.key_points)
        self.key_points_input.setTabChangesFocus(True)  # Tab moves to next field
        self.key_points_input.setStyleSheet("""
            QTextEdit {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                background-color: #1e1f2e;
                color: #e5e7eb;
            }
            QTextEdit:focus {
                border: 2px solid #8b5cf6;
                padding: 11px;
            }
        """)
        self.key_points_input.setMinimumHeight(70)
        self.key_points_input.textChanged.connect(self.on_key_points_changed)
        layout.addWidget(self.key_points_input)

        # 3. EFECTUL NECONFORMITĂȚII
        effect_label = QLabel("EFECTUL NECONFORMITĂȚII *")
        effect_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #e5e7eb;")
        layout.addWidget(effect_label)

        self.effect_combo = QComboBox()
        self.effect_combo.addItems([
            "Urmatorul proces este afectat",
            "Asamblarea finala si clientul sunt afectati",
            "Performanta produsului este afectata",
            "Operatorul se poate rani"
        ])
        self.effect_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #3b3d4f;
                border-radius: 6px;
                padding: 10px 12px;
                font-size: 14px;
                background-color: #1e1f2e;
                color: #e5e7eb;
            }
            QComboBox:focus {
                border: 2px solid #8b5cf6;
                padding: 9px 11px;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #9ca3af;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #3b3d4f;
                background-color: #252636;
                color: #e5e7eb;
                selection-background-color: #2d2f3f;
                selection-color: #e5e7eb;
            }
        """)

        # Set current value
        if self.step.effect:
            index = self.effect_combo.findText(self.step.effect)
            if index >= 0:
                self.effect_combo.setCurrentIndex(index)
            else:
                self.effect_combo.setCurrentIndex(0)
                self.step.effect = self.effect_combo.currentText()
        else:
            self.effect_combo.setCurrentIndex(0)
            self.step.effect = self.effect_combo.currentText()

        self.effect_combo.currentTextChanged.connect(self.on_effect_changed)
        layout.addWidget(self.effect_combo)

        # NOTE SUPLIMENTARE SECTION REMOVED - not needed!

        layout.addStretch()

        return panel

    def create_action_buttons(self) -> QWidget:
        """Create action buttons - CLEAN"""
        widget = QFrame()
        widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border-top: 1px solid #e2e8f0;
            }
        """)
        widget.setFixedHeight(64)

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(24, 12, 24, 12)

        # Delete button - only red when hovered
        delete_btn = QPushButton()
        delete_icon = qta.icon('fa5s.trash', color='#64748b')
        delete_btn.setIcon(delete_icon)
        delete_btn.setIconSize(QSize(14, 14))
        delete_btn.setText("  Șterge Pas")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #64748b;
                border: 1px solid #e2e8f0;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 500;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #fef2f2;
                color: #ef4444;
                border-color: #ef4444;
            }
        """)
        delete_btn.clicked.connect(self.delete_requested.emit)
        layout.addWidget(delete_btn)

        layout.addStretch()

        # Info label - subtle
        info = QLabel("Salvare automată activată")
        info.setStyleSheet("color: #94a3b8; font-size: 13px;")
        layout.addWidget(info)

        return widget

    def on_description_changed(self):
        """Handle description change - debounced"""
        self.step.description = self.description_input.toPlainText()
        self.change_timer.start()  # Restart timer (debounce)

    def on_key_points_changed(self):
        """Handle key points change - debounced"""
        self.step.key_points = self.key_points_input.toPlainText()
        self.change_timer.start()  # Restart timer (debounce)

    def on_notes_changed(self):
        """Handle notes change - debounced"""
        self.step.notes = self.notes_input.toPlainText()
        self.change_timer.start()  # Restart timer (debounce)

    def on_effect_changed(self, text: str):
        """Handle effect change - immediate (dropdown)"""
        self.step.effect = text
        self.step_changed.emit()  # No debounce for dropdown

    def emit_step_changed(self):
        """Emit step_changed signal (called by debounce timer)"""
        self.step_changed.emit()

    def on_image_annotation_changed(self):
        """Handle image annotation change"""
        if self.step.has_image():
            annotated = self.image_widget.get_image()
            if annotated:
                self.step_changed.emit()

    def select_image(self):
        """Select a new image"""
        from PyQt6.QtWidgets import QFileDialog
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Selectează Imagine",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            self.step.image_path = file_path
            self.image_widget.set_image(file_path)
            self.step_changed.emit()

    def remove_image(self):
        """Remove the current image"""
        self.step.image_path = None
        self.image_widget.clear_image()  # Clear image completely, not just annotations
        self.step_changed.emit()

    def update_step_number(self, number: int, total: int):
        """Update step number display"""
        self.step.number = number
        self.total_steps = total
