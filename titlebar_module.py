
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

# --- UI: edit freely -------------------------------------------------------------
TITLE_BAR_PADDING = (8, 8, 8, 0)  # left, top, right, bottom; the top matches the sides so the buttons clear the window edge
TITLE_BAR_HEIGHT = 32             # a 24 px button plus the top padding
# ---------------------------------------------------------------------------------

class TitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.offset = None

        self.setFixedHeight(TITLE_BAR_HEIGHT)
        self.setObjectName("titleBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(*TITLE_BAR_PADDING)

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
