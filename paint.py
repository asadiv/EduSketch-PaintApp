from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QWidget, QMessageBox,QStatusBar,QFileDialog
)
from PySide6.QtGui import (
    QPixmap, QPainter, QPen, QColor, QIcon,QAction
)
from PySide6.QtCore import QSize, Qt


# === Custom Canvas Widget ===
class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        # self.image is a pixmap which stores the drawing
        self.image = QPixmap(self.size())  
        self.image.fill(Qt.white)
        self.pen = QPen(Qt.black, 6, Qt.SolidLine, Qt.RoundCap) #pen properties to be used
        self.last_point = None   #used for tracking last point, helps in drawing a line between points
        self.current_tool = None  # Track which tool is active (brush, etc.)

    def set_tool(self, tool_name):  #called when u click brush tool
        self.current_tool = tool_name

    def clear_canvas(self):
        self.image.fill(Qt.white)
        self.update()

    #every time canvas widget resizes or refreshes this fun is called and it draws the painting stored in self.image(a pixmap)
    def paintEvent(self, event): 
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.image)

    def resizeEvent(self, event):
        # Keep previous drawing when resized
        new_image = QPixmap(self.size())
        new_image.fill(Qt.white)
        painter = QPainter(new_image) #newimage will be used for painting now
        painter.drawPixmap(0, 0, self.image) #copy painting to newimage
        painter.end()
        self.image = new_image

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.current_tool == "brush":
            #this is the last point(choosed as u click first time) now as you move mouse dots will connect starting from this point
            self.last_point = event.position().toPoint()  # this gives cordinates of cursor
    #called whenever mouse is moved 
    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton and self.current_tool == "brush" and self.last_point:
            painter = QPainter(self.image)
            painter.setPen(self.pen)
            current_point = event.position().toPoint() #current cursor position
            painter.drawLine(self.last_point, current_point) #connect last dot and now current dot(position of cursor)
            painter.end()
            self.last_point = current_point
            self.update()

    def mouseReleaseEvent(self, event):
        self.last_point = None
    
    def save_image(self, filename):
        self.image.save(filename)



# === Main Window ===
class mainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("EduSketch")
        self.setMinimumSize(800, 600)  
        self.statusBar()

        # === Menu Bar ===
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("&File")
        save_action = file_menu.addAction("Save")
        save_action.triggered.connect(self.saveCanvas)
        quit_action = file_menu.addAction("Quit")
        quit_action.triggered.connect(self.quit_function)

        # to be implemented later
        edit_menu = menu_bar.addMenu("&Edit")
        edit_menu.addAction("Undo")
        edit_menu.addAction("Redo")
        edit_menu.addAction("Canvas Color")
        edit_menu.addAction("Clear Canvas")  # just connect the clearCanvas() function

        # === Canvas ===
        self.canvas = Canvas() #self.canvas is an object of Canvas class defined above and handles all painting
        self.setCentralWidget(self.canvas) #central widget to be shown on main area

        # === Toolbar ===
        tool_bar = QToolBar("Tools", self)
        tool_bar.setIconSize(QSize(24, 24))
        self.addToolBar(tool_bar) #add tool bar to mainwindow

        # Brush Tool
        self.brush_action = QAction(QIcon("pen.jpg"), "Brush", self)
        self.brush_action.setStatusTip("Use Brush Tool")
        self.brush_action.setCheckable(True)
        self.brush_action.triggered.connect(self.useBrush) #call usebrush() when clicked
        tool_bar.addAction(self.brush_action)

        tool_bar.addSeparator() #creates a line between tools

        # Clear Canvas Tool
        clear_action = QAction( "Clear Canvas", self)
        clear_action.setStatusTip("Clear the drawing area")
        clear_action.triggered.connect(self.clearCanvas) #call clearCanvas() when clicked
        tool_bar.addAction(clear_action)

    def useBrush(self):
        if self.brush_action.isChecked():
            self.canvas.set_tool("brush") #call function in canvas class to set currentTool to brush
        else:
            self.canvas.set_tool(None)

    def clearCanvas(self):
        self.canvas.clear_canvas()

    def saveCanvas(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Image",
            "",
            "PNG Files (*.png);;JPEG Files (*.jpg);;All Files (*)"
    )
        if file_path:
            self.canvas.save_image(file_path) #calling save_image() function in Canvas class
    def quit_function(self):
        self.app.quit()


# === Run Application ===
app = QApplication([])
window = mainWindow()
window.show()
app.exec()
