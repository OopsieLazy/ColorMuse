import sys

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from titlebar_module import TitleBar #import the imrpved titlebar
from eyedropper import Eyedropper  # Screen colour sampler.
from PyQt6.QtGui import QColor, QPalette
from pathlib import Path

# --- UI: edit freely -------------------------------------------------------------
# Spacing follows the golden ratio: each gap is the one before it x 1.618 (3, 5, 8, 13).
GOLDEN_RATIO = 1.618
GAP_TIGHT = 3             # label to colour chip, and between the palette controls
GAP_ROW = round(GAP_TIGHT * GOLDEN_RATIO)           # 5:  between swatch rows
GAP_SECTION = round(GAP_TIGHT * GOLDEN_RATIO ** 2)  # 8:  controls to swatch list; window padding
GAP_PANEL = round(GAP_TIGHT * GOLDEN_RATIO ** 3)    # 13: colour picker to side panel
WINDOW_PADDING = (GAP_SECTION, GAP_ROW, GAP_SECTION, GAP_SECTION)  # left, top (under the title bar), right, bottom
SWATCH_LABEL_WIDTH = 212    # widest row text ("Secondary: #FFFFFF; ...") is 206 px in Segoe UI 9
SWATCH_PREVIEW_SIZE = 16
SWATCH_BORDER = "#3a3a44"
PALETTE_MODES = ["Current", "Editorial", "Mathematical"]
PALETTE_ROLES = ["Primary", "Accent", "Secondary", "Light", "Dark"]  # Top to bottom; must match generate_palette()'s keys.
HIDE_PICKER_PREVIEW = True  # Qt's dialog draws its own colour preview; False shows it.
# ---------------------------------------------------------------------------------

class MainWindow(QMainWindow):
    customColorsUpdated = pyqtSignal(list)

    def __init__(self, *args, **kwargs):
        super().__init__( *args, **kwargs)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        # No fixed size: the window opens at the size of its contents, set by the layout and WINDOW_PADDING.
        self.thread = ''
        self.ret_dir = ''
        self.dir_search = QFileDialog(self)

        # Widget Setup #
        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)
        mainLayout = QVBoxLayout()
        centralWidget.setLayout(mainLayout)
        mainLayout.setContentsMargins(0, 0, 0, 0)
        mainLayout.setSpacing(0)  # The gap under the title bar comes from WINDOW_PADDING instead.

        self.titleBar = TitleBar(self)
        mainLayout.addWidget(self.titleBar)

        self.content = QWidget()
        self.layout = QHBoxLayout(self.content)  # Colour picker on the left, palette controls on the right.
        mainLayout.addWidget(self.content)

        self.layout.setContentsMargins(*WINDOW_PADDING)
        self.layout.setSpacing(0)

        self.color_picker = QColorDialog(self)
        self.color_picker.setWindowFlags(Qt.WindowType.Widget)
        self.color_picker.setOption(QColorDialog.ColorDialogOption.NoButtons, True)
        self.color_picker.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        self.color_picker.setOptions(QColorDialog.ColorDialogOption.NoButtons)
        self.current_color = QColor("white")  # Start with a valid white base color for the initial palette.
        self.color_picker.setCurrentColor(self.current_color)  # Keep the picker and initial swatches in sync.

        self.layout.addWidget(self.color_picker, 0, Qt.AlignmentFlag.AlignTop)

        if HIDE_PICKER_PREVIEW:
            # Qt exposes no option for this, so match its private preview class by name.
            # shortcut: private class name, revisit if a Qt upgrade stops hiding it.
            for frame in self.color_picker.findChildren(QFrame):
                if frame.metaObject().className() == "QtPrivate::QColorShowLabel":
                    frame.hide()

        # Qt paints the picker frame and luminance marker from the palette, so the dark
        # sheet would leave a light strip down the bar. Give those two widgets dark roles.
        picker_palette = QPalette()
        for role, value in (
            (QPalette.ColorRole.Window, "#1b1b1f"), (QPalette.ColorRole.WindowText, "#1b1b1f"),
            (QPalette.ColorRole.Base, "#1b1b1f"), (QPalette.ColorRole.Text, "#e6e6e9"),
            (QPalette.ColorRole.Button, "#232329"), (QPalette.ColorRole.Light, "#3a3a44"),
            (QPalette.ColorRole.Midlight, "#2a2a31"), (QPalette.ColorRole.Mid, "#232329"),
            (QPalette.ColorRole.Dark, "#141417"), (QPalette.ColorRole.Shadow, "#0d0d10"),
        ):
            picker_palette.setColor(role, QColor(value))
        for widget in self.color_picker.findChildren(QWidget):
            if widget.metaObject().className() in ("QtPrivate::QColorPicker", "QtPrivate::QColorLuminancePicker"):
                widget.setPalette(picker_palette)
        self.initial_custom = [QColorDialog.customColor(i) for i in range(QColorDialog.customCount())]
        self.color_picker.currentColorChanged.connect(self.update_color_preview)

        buttons: list[QPushButton] = self.color_picker.findChildren(QPushButton)
        for btn in buttons:
            if "Custom" in btn.text():
                btn.clicked.connect(self.on_custom_color_added)
                break

        side = QWidget()  # Right of the picker, under Min/Close: everything that drives the palette.
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(0, 0, 0, 0)
        side_layout.setSpacing(0)
        side_layout.setAlignment(Qt.AlignmentFlag.AlignTop)  # Keep each block its natural height.

        controls = QWidget()  # The palette dropdown with the eyedropper button beside it.
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(GAP_TIGHT)
        controls_layout.addWidget(QLabel("Palette:"))  # Identify what the dropdown changes.
        self.palette_mode = QComboBox()  # Let artists switch palette-generation approaches.
        self.palette_mode.addItems(PALETTE_MODES)  # Offer existing, softened, and color-wheel palettes.
        self.palette_mode.setToolTip("Current: existing palette; Editorial: muted analogous tones; Mathematical: triadic color harmony.")  # Explain each mode briefly.
        controls_layout.addWidget(self.palette_mode)  # Place the dropdown beside its label.

        self.pick_btn = QPushButton("Eyedropper")  # Sample a colour straight from the screen.
        self.pick_btn.setToolTip("Pick a colour from anywhere on screen.")
        self.pick_btn.clicked.connect(self.start_eyedropper)
        controls_layout.addWidget(self.pick_btn)  # Put the button next to the dropdown.

        side_layout.addWidget(controls)
        side_layout.addSpacing(GAP_SECTION)
        self.palette_mode.currentTextChanged.connect(self.on_palette_mode_changed)  # Recompute swatches when the mode changes.

        # Removed redundant selected-color display; the Primary swatch shows the same color.
        # self.color_label = QLabel("Selected: #FFFFFF; RGB(255, 255, 255)")
        # self.color_preview = QLabel()
        # self.color_preview.setFixedSize(16, 16)
        # info_widget = QWidget()
        # info_layout = QHBoxLayout(info_widget)
        # info_layout.addWidget(self.color_label)
        # info_layout.addWidget(self.color_preview)
        # self.layout.addWidget(info_widget, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.swatches = {}

        swatch_widget = QWidget()  # The generated colours, one row per role, stacked top to bottom.
        swatch_layout = QVBoxLayout(swatch_widget)
        swatch_layout.setContentsMargins(0, 0, 0, 0)
        swatch_layout.setSpacing(GAP_ROW)  # Keep neighboring list rows close together.

        for role in PALETTE_ROLES:  # Build one label-preview pair for each palette role.
            item_widget = QWidget()  # Give this swatch its own horizontal row.
            item_layout = QHBoxLayout(item_widget)  # Place its label and preview side by side.
            item_layout.setContentsMargins(0, 0, 0, 0)  # Avoid extra padding around each pair.
            item_layout.setSpacing(GAP_TIGHT)  # Keep a small gap between the text and color box.

            label = QLabel(f"{role}: #FFFFFF; RGB(255, 255, 255)")  # Keep role, hex, and RGB together on one line.
            label.setFixedWidth(SWATCH_LABEL_WIDTH)  # Give every label the same width so all color boxes line up.
            label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)  # Align text toward the shared preview column.
            label.setWordWrap(False)  # Prevent Qt from splitting the value onto another line.

            preview = QLabel()  # Use a separate widget for the color sample.
            preview.setFixedSize(SWATCH_PREVIEW_SIZE, SWATCH_PREVIEW_SIZE)  # Keep every color box the same compact size.
            preview.setStyleSheet(f"border: 1px solid {SWATCH_BORDER}; background: white;")  # Match the sheet's edge colour.

            item_layout.addWidget(label)  # Add role text first, matching the selected-color layout.
            item_layout.addWidget(preview)  # Put the color sample beside its text.
            swatch_layout.addWidget(item_widget)  # Add one inline label-preview pair per list row.
            self.swatches[role] = (label, preview)  # Store both widgets so the color update can change them.

            # Previous single-label swatch code, retained as commented reference:
            # lbl = QLabel(role)
            # lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # lbl.setFixedSize(16, 16)
            # lbl.setStyleSheet(f"""
            #     border: 1px solid black;
            #     background-color: {self.update_color_preview};
            # """)
            # swatch_layout.addWidget(lbl)
            # self.swatches[role] = lbl

        side_layout.addWidget(swatch_widget)
        self.layout.addSpacing(GAP_PANEL)
        self.layout.addWidget(side, 0, Qt.AlignmentFlag.AlignVCenter)  # Centred against the dialog's height, which is taller.
        self.update_color_preview(self.current_color)  # Populate the list with the default white palette.

    @staticmethod
    def generate_palette(color, mode="Current"):
        h, s, v, a = color.getHsv()

        if h < 0:
            h = 0

        def from_hsv(hue, saturation=s, value=v):  # Clamp generated channels to valid HSV ranges.
            return QColor.fromHsv(
                int(hue) % 360,
                max(0, min(255, int(saturation))),
                max(0, min(255, int(value))),
                a,
            )

        if mode == "Editorial":
            accent = from_hsv(h + 24, s * 0.65, min(255, v + 12))  # Keep accents nearby and less saturated.
            secondary = from_hsv(h - 24, s * 0.55, max(0, v - 8))  # Use a second muted neighboring hue.
            light = from_hsv(h, s * 0.25, v + (255 - v) * 0.5)  # Make a softer, less saturated highlight.
            dark = from_hsv(h, s * 0.75, v * 0.55)  # Make a subdued shadow in the base hue.
        elif mode == "Mathematical":
            accent = from_hsv(h + 120)  # Use the first exact triadic hue.
            secondary = from_hsv(h + 240)  # Use the second exact triadic hue.
            light = color.lighter(130)  # Keep the standard lighter variant.
            dark = color.darker(130)  # Keep the standard darker variant.
        else:
            accent = from_hsv(h + 180)  # Preserve the existing complementary accent.
            secondary = from_hsv(h + 137.5)  # Preserve the existing golden-angle secondary hue.
            light = color.lighter(130)  # Preserve the existing highlight calculation.
            dark = color.darker(130)  # Preserve the existing shadow calculation.

        return {
            "Primary": color,
            "Accent": accent,
            "Secondary": secondary,
            "Light": light,
            "Dark": dark,
        }

    def on_custom_color_added(self):
        custom_colors = [
            QColorDialog.customColor(i)
            for i in range(QColorDialog.customCount())]
        self.customColorsUpdated.emit(custom_colors)

    def update_color_preview(self, color):

        if not color.isValid():  # Ignore invalid selections and leave the palette unchanged.
            return

        self.current_color = QColor(color)  # Remember the base color for palette-mode changes.
        # Removed redundant selected-color updates; the Primary swatch is updated below.

        palette = self.generate_palette(color, self.palette_mode.currentText())  # Generate swatches using the selected approach.

        for role, swatch_color in palette.items():
            label, preview = self.swatches[role]  # Retrieve the text and sample widgets for this role.
            label.setText(f"{role}: {swatch_color.name().upper()}; RGB({swatch_color.red()}, {swatch_color.green()}, {swatch_color.blue()})")  # Update all value parts inline on one line.
            preview.setStyleSheet(f"border: 1px solid {SWATCH_BORDER}; background-color: {swatch_color.name()};")  # Keep every palette preview border identical.

        # Previous combined-label-and-background update code, retained for reference:
        # text_color = (
        #     "white"
        #     if swatch_color.lightness() < 128
        #     else "black"
        # )
        # self.swatches[role].setText(
        #     f"{role}\n{swatch_color.name().upper()}"
        # )
        # self.swatches[role].setStyleSheet(f"""
        #     background-color: {swatch_color.name()};
        #     color: {text_color};
        #     border: 1px solid #888;
        #     font-weight: bold;
        # """)
        return palette  # The eyedropper strip shows the same values it gets from here.

    def on_palette_mode_changed(self, _mode):
        if self.current_color.isValid():  # Rebuild the palette only after a base color exists.
            self.update_color_preview(self.current_color)  # Apply the newly selected palette approach.

    def start_eyedropper(self):
        self.color_before_pick = self.current_color  # Restored if the pick is cancelled.
        self.eyedropper = Eyedropper()  # The window stays visible so its own colours can be sampled too.
        self.eyedropper.set_palette(self.current_palette().values())  # Start from the committed palette.
        self.eyedropper.hovered.connect(self.preview_picked)
        self.eyedropper.picked.connect(self.apply_picked)
        self.eyedropper.cancelled.connect(self.cancel_picked)
        self.eyedropper.show()

    def current_palette(self):
        return self.generate_palette(self.current_color, self.palette_mode.currentText())

    def preview_picked(self, color):
        if color.isValid():
            # The overlay hides the main window, so the live preview has to be drawn inside it.
            self.eyedropper.set_palette(self.update_color_preview(color).values())

    def apply_picked(self, color):
        self.color_picker.setCurrentColor(color)  # Commits and rebuilds the palette through the normal signal.

    def cancel_picked(self):
        if self.color_before_pick is not None:
            self.update_color_preview(self.color_before_pick)  # Put the committed palette back.

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(Path(__file__).with_name("style.qss").read_text(encoding="utf-8"))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
