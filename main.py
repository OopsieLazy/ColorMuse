import sys

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from titlebar_module import TitleBar #import the imrpved titlebar

class MainWindow(QMainWindow):
    customColorsUpdated = pyqtSignal(list)

    def __init__(self, *args, **kwargs):
        super().__init__( *args, **kwargs)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setFixedWidth(600)
        self.thread = ''
        self.ret_dir = ''
        self.dir_search = QFileDialog(self)

        # Widget Setup #
        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)
        mainLayout = QVBoxLayout()
        centralWidget.setLayout(mainLayout)
        mainLayout.setContentsMargins(0,4,0,0)

        self.titleBar = TitleBar(self)
        mainLayout.addWidget(self.titleBar)

        self.content = QWidget()
        self.layout = QVBoxLayout(self.content)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        mainLayout.addWidget(self.content)

        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.layout.setContentsMargins(4,0,4,4)
        self.layout.setSpacing(0)

        self.color_picker = QColorDialog(self)
        self.color_picker.setWindowFlags(Qt.WindowType.Widget)
        self.color_picker.setOption(QColorDialog.ColorDialogOption.NoButtons, True)
        self.color_picker.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        self.color_picker.setOptions(QColorDialog.ColorDialogOption.NoButtons)

        self.layout.addWidget(self.color_picker, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.initial_custom = [QColorDialog.customColor(i) for i in range(QColorDialog.customCount())]
        self.color_picker.currentColorChanged.connect(self.update_color_preview)

        buttons: list[QPushButton] = self.color_picker.findChildren(QPushButton)
        for btn in buttons:
            if "Custom" in btn.text():
                btn.clicked.connect(self.on_custom_color_added)
                break

        self.color_label = QLabel("No color selected")
        self.color_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.color_preview = QLabel()
        self.color_preview.setFixedSize(16, 16)
        self.color_preview.setStyleSheet("""
                      border: 1px solid black;
                      background: white;
                  """)
        info_widget = QWidget()
        info_layout = QHBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(self.color_label)
        info_layout.addWidget(self.color_preview)
        self.layout.addWidget(info_widget,alignment=Qt.AlignmentFlag.AlignHCenter)

    def on_custom_color_added(self):
        custom_colors = [
            QColorDialog.customColor(i)
            for i in range(QColorDialog.customCount())]
        self.customColorsUpdated.emit(custom_colors)

    def update_color_preview(self, color):
        if not color.isValid():
            self.color_label.setText("No color selected")
            self.color_preview.setStyleSheet("""
                border: 1px solid black;
                background: white;
            """)
            return

        hex_value = color.name().upper()

        self.color_label.setText(
            f"{hex_value} | RGB({color.red()}, {color.green()}, {color.blue()})"
        )

        self.color_preview.setStyleSheet(f"""
            border: 1px solid black;
            background-color: {hex_value};
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # app.setStyleSheet(qss_style_default)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
