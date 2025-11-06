"""Sidebar navigation widget for steps - Clean redesign"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QFont, QIcon
from typing import List, Optional
import qtawesome as qta
from ..models.work_instruction import Step


class StepListItem(QFrame):
    """Individual step item in the sidebar - Clean design"""

    clicked = pyqtSignal(int)
    delete_requested = pyqtSignal(int)

    def __init__(self, step: Step, index: int, parent=None):
        super().__init__(parent)
        self.step = step
        self.index = index
        self.is_selected = False

        self.init_ui()

    def init_ui(self):
        """Initialize the UI - RESPONSIVE"""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)  # Reduced for responsiveness
        layout.setSpacing(12)  # Reduced spacing

        # Step number badge - responsive size
        self.number_label = QLabel(str(self.step.number))
        self.number_label.setMinimumSize(32, 32)
        self.number_label.setMaximumSize(36, 36)
        self.number_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.number_label.setStyleSheet("""
            QLabel {
                background-color: #2d2f3f;
                color: #8b5cf6;
                border: 2px solid #8b5cf6;
                border-radius: 16px;
                font-size: 14px;
                font-weight: 600;
            }
        """)
        layout.addWidget(self.number_label, 0)  # Don't stretch

        # Content section - responsive
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        # Step title (responsive truncation)
        title = self.step.description[:30] if self.step.description else f"Pas {self.step.number}"
        if len(self.step.description) > 30:
            title = title + "..."

        self.title_label = QLabel(title)
        self.title_label.setWordWrap(False)
        self.title_label.setStyleSheet("""
            QLabel {
                font-weight: 500;
                font-size: 13px;
                color: #e5e7eb;
            }
        """)
        self.title_label.setMinimumHeight(18)
        self.title_label.setMaximumHeight(22)
        content_layout.addWidget(self.title_label)

        # Status indicators - minimal icons, same color
        status_layout = QHBoxLayout()
        status_layout.setSpacing(12)

        status_count = 0
        if self.step.has_image():
            status_count += 1
        if self.step.notes:
            status_count += 1
        if self.step.effect:
            status_count += 1

        if status_count > 0:
            # Single status indicator
            status_label = QLabel(f"{status_count}/3 completat")
            status_label.setStyleSheet("font-size: 12px; color: #9ca3af;")
            status_layout.addWidget(status_label)

        status_layout.addStretch()
        content_layout.addLayout(status_layout)

        layout.addLayout(content_layout, 1)  # Stretch to fill

        # Delete button - compact and always visible
        self.delete_btn = QPushButton()
        delete_icon = qta.icon('fa5s.trash', color='#ef4444')
        self.delete_btn.setIcon(delete_icon)
        self.delete_btn.setIconSize(QSize(12, 12))
        self.delete_btn.setMinimumSize(24, 24)
        self.delete_btn.setMaximumSize(28, 28)
        self.delete_btn.setToolTip("Șterge pas")
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgba(239, 68, 68, 0.2);
            }
        """)
        self.delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.index))
        layout.addWidget(self.delete_btn, 0)  # Don't stretch

        # Thumbnail (if has image) - responsive size
        if self.step.has_image():
            self.thumb_label = QLabel()
            self.thumb_label.setMinimumSize(40, 40)
            self.thumb_label.setMaximumSize(48, 48)
            self.thumb_label.setScaledContents(False)
            self.thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.thumb_label.setStyleSheet("""
                QLabel {
                    border: 1px solid #3b3d4f;
                    border-radius: 6px;
                    background-color: #2d2f3f;
                }
            """)

            try:
                pixmap = QPixmap(self.step.image_path)
                if not pixmap.isNull():
                    scaled = pixmap.scaled(
                        46, 46,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self.thumb_label.setPixmap(scaled)
            except:
                pass

            layout.addWidget(self.thumb_label, 0)  # Don't stretch

        self.update_style()

    def update_style(self):
        """Update the style based on selection state"""
        if self.is_selected:
            self.setStyleSheet("""
                StepListItem {
                    background-color: #2d2f3f;
                    border-left: 3px solid #8b5cf6;
                    border-radius: 8px;
                }
            """)
        else:
            self.setStyleSheet("""
                StepListItem {
                    background-color: #252636;
                    border-left: 3px solid transparent;
                    border-radius: 8px;
                }
                StepListItem:hover {
                    background-color: #2d2f3f;
                    border-left: 3px solid #3b3d4f;
                }
            """)

    def set_selected(self, selected: bool):
        """Set selection state"""
        self.is_selected = selected
        self.update_style()

    # enterEvent and leaveEvent removed - delete button always visible now

    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.index)
        super().mousePressEvent(event)


class SidebarWidget(QWidget):
    """Sidebar widget for step navigation - Clean redesign"""

    step_selected = pyqtSignal(int)
    add_step_requested = pyqtSignal()
    delete_step_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.step_items: List[StepListItem] = []
        self.current_index = -1

        # Set minimum width for responsive design
        self.setMinimumWidth(250)

        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header - clean white
        header = self.create_header()
        layout.addWidget(header)

        # Scroll area for steps
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #252636;
            }
            QScrollBar:vertical {
                border: none;
                background-color: #1e1f2e;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #3b3d4f;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #4b4d5f;
            }
        """)

        self.steps_container = QWidget()
        self.steps_container.setStyleSheet("""
            QWidget {
                background-color: #252636;
            }
        """)
        self.steps_layout = QVBoxLayout(self.steps_container)
        self.steps_layout.setContentsMargins(12, 12, 12, 12)
        self.steps_layout.setSpacing(8)
        self.steps_layout.addStretch()

        scroll.setWidget(self.steps_container)
        layout.addWidget(scroll, 1)

        # Add step button at bottom - clean blue
        add_btn = QPushButton()
        add_btn_icon = qta.icon('fa5s.plus', color='white')
        add_btn.setIcon(add_btn_icon)
        add_btn.setIconSize(QSize(16, 16))
        add_btn.setText("  Adaugă Pas Nou")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                color: white;
                border: none;
                padding: 14px;
                font-size: 14px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
            QPushButton:pressed {
                background-color: #6d28d9;
            }
        """)
        add_btn.clicked.connect(self.add_step_requested.emit)
        layout.addWidget(add_btn)

    def create_header(self) -> QWidget:
        """Create sidebar header - clean design"""
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background-color: #252636;
            }
        """)

        layout = QVBoxLayout(header)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        title = QLabel("Pași de Lucru")
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: 600;
                color: #e5e7eb;
            }
        """)
        layout.addWidget(title)

        return header

    def set_steps(self, steps: List[Step]):
        """Set the list of steps"""
        # Clear existing items
        for item in self.step_items:
            self.steps_layout.removeWidget(item)
            item.deleteLater()
        self.step_items.clear()

        # Add new items
        for i, step in enumerate(steps):
            item = StepListItem(step, i)
            item.clicked.connect(self.on_step_clicked)
            item.delete_requested.connect(self.delete_step_requested.emit)
            self.step_items.append(item)
            self.steps_layout.insertWidget(i, item)

        # Select first if available
        if steps and self.current_index < 0:
            self.select_step(0)

    def add_step(self, step: Step):
        """Add a single step"""
        index = len(self.step_items)
        item = StepListItem(step, index)
        item.clicked.connect(self.on_step_clicked)
        item.delete_requested.connect(self.delete_step_requested.emit)
        self.step_items.append(item)
        self.steps_layout.insertWidget(index, item)

        # Auto-select new step
        self.select_step(index)

    def remove_step(self, index: int):
        """Remove a step"""
        if 0 <= index < len(self.step_items):
            item = self.step_items.pop(index)
            self.steps_layout.removeWidget(item)
            item.deleteLater()

            # Renumber remaining items
            for i, item in enumerate(self.step_items):
                item.index = i

            # Adjust selection
            if self.current_index >= len(self.step_items):
                self.current_index = len(self.step_items) - 1

            if self.current_index >= 0:
                self.select_step(self.current_index)

    def update_step(self, index: int):
        """Update a step's display"""
        if 0 <= index < len(self.step_items):
            # Remove old item
            old_item = self.step_items[index]
            step = old_item.step
            self.steps_layout.removeWidget(old_item)
            old_item.deleteLater()

            # Create new item
            new_item = StepListItem(step, index)
            new_item.clicked.connect(self.on_step_clicked)
            new_item.delete_requested.connect(self.delete_step_requested.emit)
            new_item.set_selected(index == self.current_index)
            self.step_items[index] = new_item
            self.steps_layout.insertWidget(index, new_item)

    def on_step_clicked(self, index: int):
        """Handle step item click"""
        self.select_step(index)
        self.step_selected.emit(index)

    def select_step(self, index: int):
        """Select a step"""
        if 0 <= index < len(self.step_items):
            # Deselect previous
            if 0 <= self.current_index < len(self.step_items):
                self.step_items[self.current_index].set_selected(False)

            # Select new
            self.current_index = index
            self.step_items[index].set_selected(True)

    def get_selected_index(self) -> int:
        """Get the currently selected step index"""
        return self.current_index
