
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

class TitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.offset = None

        self.setFixedHeight(24)
        self.setObjectName("titleBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)

        self.title = QLabel("LeColorMuse")
        layout.addWidget(self.title)

        layout.addStretch()

        self.minBtn = QPushButton("Min")
        self.minBtn.clicked.connect(self.parent().showMinimized)
        layout.addWidget(self.minBtn)

        self.closeBtn = QPushButton("Close")
        self.closeBtn.clicked.connect(self.parent().close)
        layout.addWidget(self.closeBtn)

    # Allow dragging the window
    def mousePressEvent(self, event):
        self.offset = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self.offset
            self.window().move(self.window().pos() + delta)
            self.offset = event.globalPosition().toPoint()
