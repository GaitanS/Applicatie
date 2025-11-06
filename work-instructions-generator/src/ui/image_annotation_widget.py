"""Image annotation widget with drawing tools - Clean design"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QToolBar,
    QColorDialog, QSpinBox, QFrame, QSizePolicy, QInputDialog
)
from PyQt6.QtCore import Qt, QPoint, QRect, pyqtSignal, QPointF, QSize
from PyQt6.QtGui import (
    QPixmap, QPainter, QPen, QColor, QImage, QPainterPath, QFont,
    QMouseEvent, QPaintEvent, QAction, QIcon, QTransform
)
from typing import Optional, List, Tuple
import math
import qtawesome as qta


class AnnotationMode:
    """Annotation drawing modes"""
    NONE = "none"
    ARROW = "arrow"
    RECTANGLE = "rectangle"
    CIRCLE = "circle"
    TEXT = "text"
    MEASURE = "measure"
    FREE_DRAW = "free_draw"


class Annotation:
    """Base class for annotations"""
    def __init__(self, color: QColor, thickness: int):
        self.color = color
        self.thickness = thickness

    def draw(self, painter: QPainter):
        """Draw the annotation"""
        pass


class ArrowAnnotation(Annotation):
    """Arrow annotation"""
    def __init__(self, start: QPoint, end: QPoint, color: QColor, thickness: int):
        super().__init__(color, thickness)
        self.start = start
        self.end = end

    def draw(self, painter: QPainter):
        pen = QPen(self.color, self.thickness)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        # Draw line
        painter.drawLine(self.start, self.end)

        # Draw arrowhead
        angle = math.atan2(self.end.y() - self.start.y(), self.end.x() - self.start.x())
        arrow_size = 15 + self.thickness

        p1 = QPointF(
            self.end.x() - arrow_size * math.cos(angle - math.pi / 6),
            self.end.y() - arrow_size * math.sin(angle - math.pi / 6)
        )
        p2 = QPointF(
            self.end.x() - arrow_size * math.cos(angle + math.pi / 6),
            self.end.y() - arrow_size * math.sin(angle + math.pi / 6)
        )

        painter.setBrush(self.color)
        painter.drawPolygon([QPointF(self.end), p1, p2])


class RectangleAnnotation(Annotation):
    """Rectangle annotation"""
    def __init__(self, start: QPoint, end: QPoint, color: QColor, thickness: int):
        super().__init__(color, thickness)
        self.start = start
        self.end = end

    def draw(self, painter: QPainter):
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        rect = QRect(self.start, self.end).normalized()
        painter.drawRect(rect)


class CircleAnnotation(Annotation):
    """Circle/Ellipse annotation"""
    def __init__(self, start: QPoint, end: QPoint, color: QColor, thickness: int):
        super().__init__(color, thickness)
        self.start = start
        self.end = end

    def draw(self, painter: QPainter):
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        rect = QRect(self.start, self.end).normalized()
        painter.drawEllipse(rect)


class TextAnnotation(Annotation):
    """Text annotation"""
    def __init__(self, position: QPoint, text: str, color: QColor, size: int):
        super().__init__(color, size)
        self.position = position
        self.text = text

    def draw(self, painter: QPainter):
        painter.setPen(self.color)
        font = QFont("Arial", self.thickness)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(self.position, self.text)


class MeasureAnnotation(Annotation):
    """Measurement annotation with dimension"""
    def __init__(self, start: QPoint, end: QPoint, color: QColor, thickness: int, measurement: str):
        super().__init__(color, thickness)
        self.start = start
        self.end = end
        self.measurement = measurement

    def draw(self, painter: QPainter):
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)

        # Draw measurement line
        painter.drawLine(self.start, self.end)

        # Draw end markers
        marker_size = 10
        painter.drawLine(self.start.x(), self.start.y() - marker_size,
                        self.start.x(), self.start.y() + marker_size)
        painter.drawLine(self.end.x(), self.end.y() - marker_size,
                        self.end.x(), self.end.y() + marker_size)

        # Draw measurement text
        mid_point = QPoint(
            (self.start.x() + self.end.x()) // 2,
            (self.start.y() + self.end.y()) // 2 - 20
        )
        font = QFont("Arial", 14)
        font.setBold(True)
        painter.setFont(font)

        # Background for text
        text_rect = painter.fontMetrics().boundingRect(self.measurement)
        text_rect.moveCenter(mid_point)
        text_rect.adjust(-5, -2, 5, 2)
        painter.fillRect(text_rect, QColor(255, 255, 255, 200))

        painter.drawText(mid_point.x() - text_rect.width() // 2,
                        mid_point.y() + text_rect.height() // 4,
                        self.measurement)


class FreeDrawAnnotation(Annotation):
    """Free-hand drawing annotation"""
    def __init__(self, color: QColor, thickness: int):
        super().__init__(color, thickness)
        self.points: List[QPoint] = []

    def add_point(self, point: QPoint):
        self.points.append(point)

    def draw(self, painter: QPainter):
        if len(self.points) < 2:
            return

        pen = QPen(self.color, self.thickness)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        path = QPainterPath()
        # Convert QPoint to QPointF
        path.moveTo(QPointF(self.points[0]))
        for point in self.points[1:]:
            path.lineTo(QPointF(point))

        painter.drawPath(path)


class ImageAnnotationWidget(QWidget):
    """Widget for displaying and annotating images"""

    image_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.original_image: Optional[QPixmap] = None
        self.display_image: Optional[QPixmap] = None
        self.annotations: List[Annotation] = []

        # Drawing state
        self.current_mode = AnnotationMode.NONE
        self.drawing = False
        self.start_point: Optional[QPoint] = None
        self.current_point: Optional[QPoint] = None
        self.current_annotation: Optional[Annotation] = None

        # Drawing settings - PURE ORANGE ONLY!
        self.pen_color = QColor(255, 140, 0)  # Pure Orange rgb(255,140,0)
        self.pen_thickness = 3

        # Rotation angle (0, 90, 180, 270)
        self.rotation_angle = 0

        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Toolbar
        toolbar = self.create_toolbar()
        layout.addWidget(toolbar)

        # Canvas label - dark theme with better size policy
        self.canvas_label = QLabel()
        self.canvas_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.canvas_label.setStyleSheet("""
            QLabel {
                background-color: #1e1f2e;
                border: 1px solid #3b3d4f;
                border-radius: 6px;
            }
        """)
        self.canvas_label.setMinimumSize(300, 300)
        # Allow the label to expand to fill available space
        self.canvas_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        layout.addWidget(self.canvas_label, 1)

    def create_toolbar(self) -> QWidget:
        """Create annotation toolbar - ULTRA COMPACT 2025"""
        toolbar_widget = QWidget()
        toolbar = QHBoxLayout(toolbar_widget)
        toolbar.setContentsMargins(6, 6, 6, 6)
        toolbar.setSpacing(4)
        toolbar_widget.setStyleSheet("""
            QWidget {
                background-color: #252636;
                border: 1px solid #3b3d4f;
                border-radius: 6px;
            }
        """)

        # Button style - ULTRA COMPACT, responsive 2025
        button_style = """
            QPushButton {
                background-color: #2d2f3f;
                color: #9ca3af;
                border: 1px solid #3b3d4f;
                padding: 6px;
                border-radius: 4px;
                min-width: 28px;
                max-width: 28px;
                min-height: 28px;
                max-height: 28px;
            }
            QPushButton:hover {
                background-color: #3b3d4f;
                border-color: #8b5cf6;
                color: #e5e7eb;
            }
            QPushButton:checked {
                background-color: #8b5cf6;
                border-color: #8b5cf6;
                color: white;
            }
        """

        # Mode buttons - ULTRA COMPACT with tooltips
        self.arrow_btn = QPushButton()
        self.arrow_btn.setIcon(qta.icon('fa5s.arrow-right', color='#9ca3af'))
        self.arrow_btn.setIconSize(QSize(14, 14))
        self.arrow_btn.setToolTip("Săgeată (A)")
        self.arrow_btn.setCheckable(True)
        self.arrow_btn.setStyleSheet(button_style)
        self.arrow_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.ARROW))
        toolbar.addWidget(self.arrow_btn)

        self.rect_btn = QPushButton()
        self.rect_btn.setIcon(qta.icon('fa5s.square', color='#9ca3af'))
        self.rect_btn.setIconSize(QSize(14, 14))
        self.rect_btn.setToolTip("Dreptunghi (R)")
        self.rect_btn.setCheckable(True)
        self.rect_btn.setStyleSheet(button_style)
        self.rect_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.RECTANGLE))
        toolbar.addWidget(self.rect_btn)

        self.circle_btn = QPushButton()
        self.circle_btn.setIcon(qta.icon('fa5s.circle', color='#9ca3af'))
        self.circle_btn.setIconSize(QSize(14, 14))
        self.circle_btn.setToolTip("Cerc (C)")
        self.circle_btn.setCheckable(True)
        self.circle_btn.setStyleSheet(button_style)
        self.circle_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.CIRCLE))
        toolbar.addWidget(self.circle_btn)

        self.measure_btn = QPushButton()
        self.measure_btn.setIcon(qta.icon('fa5s.ruler', color='#9ca3af'))
        self.measure_btn.setIconSize(QSize(14, 14))
        self.measure_btn.setToolTip("Măsurătoare (M)")
        self.measure_btn.setCheckable(True)
        self.measure_btn.setStyleSheet(button_style)
        self.measure_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.MEASURE))
        toolbar.addWidget(self.measure_btn)

        self.draw_btn = QPushButton()
        self.draw_btn.setIcon(qta.icon('fa5s.pen', color='#9ca3af'))
        self.draw_btn.setIconSize(QSize(14, 14))
        self.draw_btn.setToolTip("Desen liber (D)")
        self.draw_btn.setCheckable(True)
        self.draw_btn.setStyleSheet(button_style)
        self.draw_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.FREE_DRAW))
        toolbar.addWidget(self.draw_btn)

        self.text_btn = QPushButton()
        self.text_btn.setIcon(qta.icon('fa5s.font', color='#9ca3af'))
        self.text_btn.setIconSize(QSize(14, 14))
        self.text_btn.setToolTip("Text/Numere (T)")
        self.text_btn.setCheckable(True)
        self.text_btn.setStyleSheet(button_style)
        self.text_btn.clicked.connect(lambda: self.set_mode(AnnotationMode.TEXT))
        toolbar.addWidget(self.text_btn)

        # Vertical separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("background-color: #3b3d4f; max-width: 1px;")
        toolbar.addWidget(separator)

        # Color picker removed - color is fixed to pure orange rgb(255,140,0)

        # Thickness spinner - ultra compact
        self.thickness_spin = QSpinBox()
        self.thickness_spin.setMinimum(1)
        self.thickness_spin.setMaximum(10)
        self.thickness_spin.setValue(3)
        self.thickness_spin.setToolTip("Grosime linie")
        self.thickness_spin.setPrefix("")
        self.thickness_spin.valueChanged.connect(self.on_thickness_changed)
        self.thickness_spin.setStyleSheet("""
            QSpinBox {
                background-color: #2d2f3f;
                color: #e5e7eb;
                border: 1px solid #3b3d4f;
                padding: 6px 4px;
                border-radius: 4px;
                font-size: 12px;
                font-weight: 600;
                max-width: 40px;
            }
            QSpinBox:focus {
                border-color: #8b5cf6;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                width: 12px;
                border: none;
            }
        """)
        toolbar.addWidget(self.thickness_spin)

        # Vertical separator
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.VLine)
        separator2.setStyleSheet("background-color: #3b3d4f; max-width: 1px;")
        toolbar.addWidget(separator2)

        # Rotate Left button - ultra compact
        rotate_left_btn = QPushButton()
        rotate_left_btn.setIcon(qta.icon('fa5s.undo', color='#9ca3af'))
        rotate_left_btn.setIconSize(QSize(14, 14))
        rotate_left_btn.setToolTip("Rotește Stânga 90° (Q)")
        rotate_left_btn.setStyleSheet(button_style)
        rotate_left_btn.clicked.connect(self.rotate_left)
        toolbar.addWidget(rotate_left_btn)

        # Rotate Right button - ultra compact
        rotate_right_btn = QPushButton()
        rotate_right_btn.setIcon(qta.icon('fa5s.redo', color='#9ca3af'))
        rotate_right_btn.setIconSize(QSize(14, 14))
        rotate_right_btn.setToolTip("Rotește Dreapta 90° (E)")
        rotate_right_btn.setStyleSheet(button_style)
        rotate_right_btn.clicked.connect(self.rotate_right)
        toolbar.addWidget(rotate_right_btn)

        # Vertical separator
        separator3 = QFrame()
        separator3.setFrameShape(QFrame.Shape.VLine)
        separator3.setStyleSheet("background-color: #3b3d4f; max-width: 1px;")
        toolbar.addWidget(separator3)

        # Undo button - ultra compact
        undo_btn = QPushButton()
        undo_btn.setIcon(qta.icon('fa5s.reply', color='#9ca3af'))
        undo_btn.setIconSize(QSize(14, 14))
        undo_btn.setToolTip("Anulează ultimul (Ctrl+Z)")
        undo_btn.setStyleSheet(button_style)
        undo_btn.clicked.connect(self.undo_last)
        toolbar.addWidget(undo_btn)

        # Clear button - ultra compact with danger color
        clear_btn = QPushButton()
        clear_btn.setIcon(qta.icon('fa5s.trash', color='#ef4444'))
        clear_btn.setIconSize(QSize(14, 14))
        clear_btn.setToolTip("Șterge toate (Delete)")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2f3f;
                color: #ef4444;
                border: 1px solid #3b3d4f;
                padding: 6px;
                border-radius: 4px;
                min-width: 28px;
                max-width: 28px;
                min-height: 28px;
                max-height: 28px;
            }
            QPushButton:hover {
                background-color: rgba(239, 68, 68, 0.2);
                border-color: #ef4444;
            }
        """)
        clear_btn.clicked.connect(self.clear_annotations)
        toolbar.addWidget(clear_btn)

        toolbar.addStretch()

        return toolbar_widget

    def set_mode(self, mode: str):
        """Set the annotation mode"""
        self.current_mode = mode

        # Update button states
        self.arrow_btn.setChecked(mode == AnnotationMode.ARROW)
        self.rect_btn.setChecked(mode == AnnotationMode.RECTANGLE)
        self.circle_btn.setChecked(mode == AnnotationMode.CIRCLE)
        self.measure_btn.setChecked(mode == AnnotationMode.MEASURE)
        self.draw_btn.setChecked(mode == AnnotationMode.FREE_DRAW)
        self.text_btn.setChecked(mode == AnnotationMode.TEXT)

        # Update cursor
        if mode == AnnotationMode.NONE:
            self.canvas_label.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            self.canvas_label.setCursor(Qt.CursorShape.CrossCursor)

    # Color picker methods removed - color is fixed to pure orange

    def on_thickness_changed(self, value: int):
        """Handle thickness change"""
        self.pen_thickness = value

    def set_image(self, image_path: str):
        """Load an image for annotation"""
        self.original_image = QPixmap(image_path)
        if not self.original_image.isNull():
            self.annotations.clear()
            self.update_display()

    def get_image(self) -> Optional[QPixmap]:
        """Get the annotated image"""
        if not self.original_image:
            return None

        # Create a copy of the original image
        result = QPixmap(self.original_image.size())
        result.fill(Qt.GlobalColor.transparent)

        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw original image
        painter.drawPixmap(0, 0, self.original_image)

        # Scale annotations to original image size
        scale_x = self.original_image.width() / self.display_image.width()
        scale_y = self.original_image.height() / self.display_image.height()

        painter.scale(scale_x, scale_y)

        # Draw all annotations
        for annotation in self.annotations:
            annotation.draw(painter)

        painter.end()
        return result

    def update_display(self):
        """Update the display with current image and annotations - EQUAL MARGINS"""
        if not self.original_image:
            self.canvas_label.clear()
            return

        # Get ACTUAL available space with EQUAL margins on all sides
        label_width = self.canvas_label.width()
        label_height = self.canvas_label.height()

        # Use percentage-based margins to ensure image fits perfectly
        # 5% margin on each side = 10% total reduction
        margin_percent = 0.05
        available_width = int(label_width * (1 - 2 * margin_percent))
        available_height = int(label_height * (1 - 2 * margin_percent))

        # Ensure minimum size
        available_width = max(available_width, 100)
        available_height = max(available_height, 100)

        # Scale image to fit perfectly while keeping aspect ratio
        scaled = self.original_image.scaled(
            available_width,
            available_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.display_image = scaled

        # Create a pixmap for display with annotations
        display = QPixmap(scaled.size())
        display.fill(Qt.GlobalColor.transparent)

        painter = QPainter(display)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # Draw scaled image
        painter.drawPixmap(0, 0, scaled)

        # Draw annotations
        for annotation in self.annotations:
            annotation.draw(painter)

        # Draw current drawing
        if self.drawing and self.start_point and self.current_point:
            self.draw_preview(painter)

        painter.end()

        self.canvas_label.setPixmap(display)

    def draw_preview(self, painter: QPainter):
        """Draw preview of current annotation"""
        pen = QPen(self.pen_color, self.pen_thickness)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)

        if self.current_mode == AnnotationMode.ARROW:
            painter.drawLine(self.start_point, self.current_point)
        elif self.current_mode == AnnotationMode.RECTANGLE:
            rect = QRect(self.start_point, self.current_point).normalized()
            painter.drawRect(rect)
        elif self.current_mode == AnnotationMode.CIRCLE:
            rect = QRect(self.start_point, self.current_point).normalized()
            painter.drawEllipse(rect)
        elif self.current_mode == AnnotationMode.MEASURE:
            painter.drawLine(self.start_point, self.current_point)

    def _get_image_coords(self, widget_pos: QPoint) -> Optional[QPoint]:
        """Convert widget coordinates to image coordinates - FIXED"""
        if not self.display_image:
            return None

        # Get position relative to canvas label
        label_pos = self.canvas_label.mapFrom(self, widget_pos)

        # Calculate offset of pixmap within centered label
        pixmap = self.canvas_label.pixmap()
        if not pixmap:
            return None

        # Label size vs pixmap size - pixmap is centered
        label_rect = self.canvas_label.rect()
        pixmap_rect = pixmap.rect()

        # Calculate offset where pixmap starts (centered in label)
        offset_x = (label_rect.width() - pixmap_rect.width()) // 2
        offset_y = (label_rect.height() - pixmap_rect.height()) // 2

        # Translate to pixmap coordinates
        image_x = label_pos.x() - offset_x
        image_y = label_pos.y() - offset_y

        # Check if click is within pixmap bounds
        if 0 <= image_x < pixmap_rect.width() and 0 <= image_y < pixmap_rect.height():
            return QPoint(image_x, image_y)

        return None

    def mousePressEvent(self, event: QMouseEvent):
        """Handle mouse press - FIXED COORDINATES"""
        if self.current_mode == AnnotationMode.NONE or not self.display_image:
            return

        # Get position relative to image with correct offset
        pos = self._get_image_coords(event.pos())
        if not pos:
            return

        # TEXT mode is special - just click, no drag
        if self.current_mode == AnnotationMode.TEXT:
            self.start_point = pos
            return

        self.drawing = True
        self.start_point = pos

        if self.current_mode == AnnotationMode.FREE_DRAW:
            self.current_annotation = FreeDrawAnnotation(self.pen_color, self.pen_thickness)
            self.current_annotation.add_point(pos)

    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle mouse move - FIXED COORDINATES"""
        if not self.drawing:
            return

        pos = self._get_image_coords(event.pos())
        if not pos:
            return

        self.current_point = pos

        if self.current_mode == AnnotationMode.FREE_DRAW and self.current_annotation:
            self.current_annotation.add_point(pos)

        self.update_display()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Handle mouse release - FIXED COORDINATES"""
        # Special handling for TEXT mode
        if self.current_mode == AnnotationMode.TEXT and self.start_point:
            # Show input dialog for text
            text, ok = QInputDialog.getText(
                self,
                "Adaugă Text/Număr",
                "Introdu textul sau numărul:"
            )

            if ok and text:
                # Use pen_thickness as font size
                annotation = TextAnnotation(self.start_point, text, self.pen_color, self.pen_thickness * 4)
                self.annotations.append(annotation)
                self.update_display()
                self.image_changed.emit()

            self.start_point = None
            return

        if not self.drawing:
            return

        self.drawing = False
        pos = self._get_image_coords(event.pos())
        if not pos:
            pos = self.current_point if self.current_point else self.start_point

        if self.current_mode == AnnotationMode.ARROW:
            annotation = ArrowAnnotation(self.start_point, pos, self.pen_color, self.pen_thickness)
            self.annotations.append(annotation)

        elif self.current_mode == AnnotationMode.RECTANGLE:
            annotation = RectangleAnnotation(self.start_point, pos, self.pen_color, self.pen_thickness)
            self.annotations.append(annotation)

        elif self.current_mode == AnnotationMode.CIRCLE:
            annotation = CircleAnnotation(self.start_point, pos, self.pen_color, self.pen_thickness)
            self.annotations.append(annotation)

        elif self.current_mode == AnnotationMode.MEASURE:
            # Calculate pixel distance
            dx = pos.x() - self.start_point.x()
            dy = pos.y() - self.start_point.y()
            distance = math.sqrt(dx * dx + dy * dy)
            measurement = f"{distance / 100:.3f}"  # Simple scaling

            annotation = MeasureAnnotation(
                self.start_point, pos, self.pen_color, self.pen_thickness, measurement
            )
            self.annotations.append(annotation)

        elif self.current_mode == AnnotationMode.FREE_DRAW and self.current_annotation:
            self.annotations.append(self.current_annotation)
            self.current_annotation = None

        self.start_point = None
        self.current_point = None
        self.update_display()
        self.image_changed.emit()

    def undo_last(self):
        """Remove the last annotation"""
        if self.annotations:
            self.annotations.pop()
            self.update_display()
            self.image_changed.emit()

    def clear_annotations(self):
        """Clear all annotations"""
        self.annotations.clear()
        self.update_display()
        self.image_changed.emit()

    def clear_image(self):
        """Clear the image completely (for remove button)"""
        self.original_image = None
        self.display_image = None
        self.annotations.clear()
        self.rotation_angle = 0
        self.canvas_label.clear()
        self.image_changed.emit()

    def rotate_left(self):
        """Rotate image 90° counter-clockwise"""
        if not self.original_image:
            return
        self._apply_rotation(-90)

    def rotate_right(self):
        """Rotate image 90° clockwise"""
        if not self.original_image:
            return
        self._apply_rotation(90)

    def _apply_rotation(self, angle: int):
        """Apply rotation to original image

        Args:
            angle: Rotation angle in degrees (positive = clockwise, negative = counter-clockwise)
        """
        if not self.original_image:
            return

        # Rotate the image by the specified angle
        transform = QTransform()
        transform.rotate(angle)

        # Apply rotation to original image (modifies it permanently)
        self.original_image = self.original_image.transformed(
            transform,
            Qt.TransformationMode.SmoothTransformation
        )

        # Clear annotations after rotation (they would be misaligned)
        self.annotations.clear()

        # Update display
        self.update_display()
        self.image_changed.emit()

    def resizeEvent(self, event):
        """Handle widget resize"""
        super().resizeEvent(event)
        if self.original_image:
            self.update_display()
