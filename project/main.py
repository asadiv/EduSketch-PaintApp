from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QWidget, QMessageBox,
    QStatusBar, QFileDialog, QColorDialog, QSlider, QLabel, QHBoxLayout,QToolButton,
)
from PySide6.QtGui import (
    QPixmap, QPainter, QPen, QColor, QIcon, QAction,QFont,QKeySequence,QShortcut
)
from PySide6.QtCore import QSize, Qt,QSettings

import sys, os

def resource_path(relative_path):
    """ Get absolute path to resource (for PyInstaller) """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# ===================== Canvas =====================
class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.image = QPixmap(self.size())
        self.image.fill(Qt.transparent)  # only drawings
        self.background_color = Qt.white

        self.pen = QPen(Qt.black, 6, Qt.SolidLine, Qt.RoundCap)
        self.eraser_pen = QPen(Qt.transparent, 20, Qt.SolidLine, Qt.RoundCap)

        self.last_point = None
        self.current_tool = None

        # History
        self.history = []  # stores QPixmap copies
        self.history_index = -1  # points to current state
        self.max_history = 20  # optional, to limit memory

    def set_tool(self, tool_name):
        self.current_tool = tool_name

    def set_brush_size(self, size):
        self.pen.setWidth(size)
        self.eraser_pen.setWidth(size * 3)

    def clear_canvas(self):
        self.image.fill(Qt.transparent)  # keep background separate
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.background_color)  # fill full widget
        painter.drawPixmap(0, 0, self.image)

    def resizeEvent(self, event):
        new_img = QPixmap(self.size())
        new_img.fill(Qt.transparent)  # only drawings, background handled separately
        p = QPainter(new_img)
        p.drawPixmap(0, 0, self.image)
        p.end()
        self.image = new_img

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.last_point = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton and self.last_point:
            painter = QPainter(self.image)

            if self.current_tool == "brush":
                painter.setPen(self.pen)
            elif self.current_tool == "eraser":
                painter.setCompositionMode(QPainter.CompositionMode_Clear)
                eraser = QPen(Qt.transparent, self.eraser_pen.width(), Qt.SolidLine, Qt.RoundCap)
                painter.setPen(eraser)
            else:
                return

            current_point = event.position().toPoint()
            painter.drawLine(self.last_point, current_point)
            painter.end()
            self.last_point = current_point
            self.update()

    def mouseReleaseEvent(self, event):
        if self.last_point:
        # Add a copy of current image to history
            self.add_history()
            self.last_point = None
    
    def add_history(self):
        # If we undid and then draw, discard forward history
        if self.history_index < len(self.history) - 1:
            self.history = self.history[:self.history_index + 1]

        # Add a copy
        self.history.append(self.image.copy())
        # Limit history size
        if len(self.history) > self.max_history:
            self.history.pop(0)
        else:
            self.history_index += 1

    def undo(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.image = self.history[self.history_index].copy()
            self.update()

    def redo(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.image = self.history[self.history_index].copy()
            self.update()


    def save_image(self, filename):
        final_image = QPixmap(self.size())
        final_image.fill(self.background_color)

        painter = QPainter(final_image)
        painter.drawPixmap(0, 0, self.image)
        painter.end()

        final_image.save(filename)

    
    def change_background(self, color):
        self.background_color = color
        self.eraser_pen.setColor(color)
        self.update()  # repaint


# ===================== Main Window =====================
class mainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("EduSketch")
        self.setWindowIcon(QIcon(resource_path("icons/appicon.png")))
        self.setMinimumSize(900, 600)
        self.statusBar()

        self.canvas = Canvas()
        self.setCentralWidget(self.canvas)

        self.settings = QSettings("EduSketchCompany", "EduSketchApp")
        # Load saved color or use default black
        saved_color = self.settings.value("brush_color", "#000000")
        self.canvas.pen.setColor(QColor(saved_color))

        canvasColor = self.settings.value("canvas_color","#FFFFFF")
        self.canvas.change_background(QColor(canvasColor))
        self.canvas.eraser_pen.setColor(QColor(canvasColor))

         # === Menu Bar ===
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("&File")
        save_action = file_menu.addAction("Save")
        save_action.triggered.connect(self.saveCanvas)
        quit_action = file_menu.addAction("Quit")
        quit_action.triggered.connect(self.quit_function)

        # to be implemented later
        edit_menu = menu_bar.addMenu("&Edit")

        changeCanvasColor = edit_menu.addAction("Change Canvas Color")
        changeCanvasColor.triggered.connect(self.changeCanvasCol)

        # Toolbar
        toolbar = QToolBar("Tools", self)
        toolbar.setIconSize(QSize(28, 28))
        self.addToolBar(toolbar)

        # Brush tool
        self.brush_action = QAction(QIcon(resource_path("icons/pen.png")), "Brush", self)
        self.brush_action.setStatusTip("Use Brush Tool")
        self.brush_action.setShortcut("p")
        self.brush_action.setCheckable(True)
        self.brush_action.triggered.connect(self.use_brush)
        toolbar.addAction(self.brush_action)

        toolbar.addSeparator()

        # Eraser tool
        self.eraser_action = QAction(QIcon(resource_path("icons/eraser.png")), "Eraser", self)
        self.eraser_action.setStatusTip("Use Eraser Tool")
        self.eraser_action.setShortcut("e")
        self.eraser_action.setCheckable(True)
        self.eraser_action.triggered.connect(self.use_eraser)
        toolbar.addAction(self.eraser_action)

        toolbar.addSeparator()

        pix = QPixmap(20, 20) # Create color preview icon from saved color
        pix.fill(QColor(saved_color))
        self.color_action = QAction(QIcon(pix), "Color", self)
        self.color_action.triggered.connect(self.pick_color)
        self.color_action.setStatusTip("Change color of brush")
        toolbar.addAction(self.color_action)

        toolbar.addSeparator()

        # Brush Size Slider
        size_label = QLabel("Size:")
        size_label.setStatusTip("change size of brush")
        toolbar.addWidget(size_label)
        spacer = QWidget()
        spacer.setFixedWidth(10)
        toolbar.addWidget(spacer)

        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setStatusTip("Change brush size")
        self.size_slider.setRange(1, 50)
        self.size_slider.setValue(6)
        self.size_slider.setFixedWidth(130)
        self.increase_shortcut = QShortcut(QKeySequence("]"), self)
        self.increase_shortcut.activated.connect(self.increase_brush_size)

        self.decrease_shortcut = QShortcut(QKeySequence("["), self)
        self.decrease_shortcut.activated.connect(self.decrease_brush_size)
        # slider appearance
        self.size_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #3a3a3a;
                height: 4px;
                border-radius: 2px;
            }

            QSlider::sub-page:horizontal {
                background: #3fa9f5;
                border-radius: 2px;
            }

            QSlider::handle:horizontal {
                background: #f0f0f0;
                border: 1px solid #888;
                width: 10px;
                height: 10px;
                border-radius: 5px;
                margin: -4px 0;
            }

            QSlider::handle:horizontal:hover {
                background: #ffffff;
                border: 1px solid #3fa9f5;
            }
        """)

        self.size_slider.valueChanged.connect(self.change_brush_size)
        toolbar.addWidget(self.size_slider)

        toolbar.addSeparator()
        # Menu actions
        undo_action = QAction(QIcon.fromTheme("edit-undo"), "Undo", self)
        undo_action.setStatusTip("undo last stroke")
        undo_action.setShortcut("Ctrl+Z")
        undo_action.triggered.connect(self.canvas.undo)

        redo_action = QAction(QIcon.fromTheme("edit-redo"), "Redo", self)
        redo_action.setStatusTip("redo last stroke")
        redo_action.setShortcut("Ctrl+Y")
        redo_action.triggered.connect(self.canvas.redo)

        # Add to menu
        edit_menu.addAction(undo_action)
        edit_menu.addAction(redo_action)

        # Add same actions to toolbar
        toolbar.addAction(undo_action)
        toolbar.addSeparator()
        toolbar.addAction(redo_action)

        toolbar.addSeparator()

        # Clear button
        clear_btn = QToolButton()
        clear_btn.setText("Clear")
        clear_btn.setStatusTip("clear the whole canvas")
        clear_btn.setShortcut("c")
        clear_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        clear_btn.setStyleSheet("color: #333333; padding: 4px 8px;")
        clear_btn.clicked.connect(self.canvas.clear_canvas)
        toolbar.addWidget(clear_btn)

        toolbar.addSeparator()

        # Save
        save_btn = QToolButton()
        save_btn.setText("Save")
        save_btn.setStatusTip("save the drawing as an image")
        save_btn.setShortcut("Ctrl+S")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setStyleSheet("color: #333333; padding: 4px 8px;")
        save_btn.clicked.connect(self.saveCanvas)
        toolbar.addWidget(save_btn)
        
        # Mutual exclusivity
        self.tool_actions = [self.brush_action, self.eraser_action]

        self.showMaximized()

    def uncheck_all_tools(self):
        for a in self.tool_actions:
            a.setChecked(False)

    def use_brush(self):
        self.uncheck_all_tools()
        self.brush_action.setChecked(True)
        self.canvas.set_tool("brush")

    def use_eraser(self):
        self.uncheck_all_tools()
        self.eraser_action.setChecked(True)
        self.canvas.set_tool("eraser")

    def change_brush_size(self, size):
        self.canvas.set_brush_size(size)

    def saveCanvas(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Image", "", "PNG (*.png);;JPEG (*.jpg)")
        if path:
            self.canvas.save_image(path)
    def quit_function(self):
        QApplication.quit()
    def pick_color(self):
        color = QColorDialog.getColor()

        if color.isValid():
            # Apply brush color
            self.canvas.pen.setColor(color)

            # Update color preview on toolbar
            pix = QPixmap(20, 20)
            pix.fill(color)
            self.color_action.setIcon(QIcon(pix))

            # Save color to settings
            self.settings.setValue("brush_color", color.name())
    def changeCanvasCol(self):
        color = QColorDialog.getColor()

        if color.isValid():
            self.canvas.change_background(color)
            self.canvas.eraser_pen.setColor(color)

            # Save color to settings
            self.settings.setValue("canvas_color", color.name())
    def increase_brush_size(self):
        value = self.size_slider.value()
        if value < self.size_slider.maximum():
            self.size_slider.setValue(value + 1)

    def decrease_brush_size(self):
        value = self.size_slider.value()
        if value > self.size_slider.minimum():
            self.size_slider.setValue(value - 1)
        



# ===================== Run =====================
app = QApplication([])
window = mainWindow()
window.show()
app.exec()