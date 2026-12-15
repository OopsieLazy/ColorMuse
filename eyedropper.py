from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QColor, QCursor, QGuiApplication, QPainter, QPainterPath, QFont, QFontMetrics, QPen
from PyQt6.QtCore import Qt, QPoint, QPointF, QSizeF, QRectF, pyqtSignal

# --- Magnifier look: edit freely -------------------------------------------------
LOUPE_ZOOM = 3          # magnifier pixels per screen pixel
LOUPE_SPAN = 15         # screen pixels covered by the magnifier
LOUPE_OFFSET = QPoint(14, 14)   # distance from the cursor
LOUPE_RADIUS = 6        # corner rounding of the magnifier

SHOW_HEX_BAR = True     # the translucent strip under the magnifier
BAR_WIDTH = 64          # may exceed the glass; it is centred under it
BAR_HEIGHT = 18
BAR_COLOR = "#141417"
BAR_OPACITY = 235
BAR_RADIUS = 5
BAR_PADDING = 4         # space at each end of the strip
HEX_FONT_POINT = 7      # shrinks automatically if the hex would not fit
HEX_TEXT_COLOR = "#e6e6e9"
SWATCH_SIZE = 8         # colour chip inside the bar; set 0 to drop it
SWATCH_RADIUS = 2
SWATCH_GAP = 4          # gap between chip and hex text

SHOW_PALETTE_STRIP = True  # live preview: one chip per generated role, under the hex block
STRIP_CHIP_SIZE = 10
STRIP_CHIP_GAP = 2
STRIP_CHIP_RADIUS = 2
STRIP_CHIP_BORDER = "#55555f"  # outline so dark chips show on the dark strip; "" for none

CROSSHAIR_ARM = 10      # half-length of the cursor crosshair
CROSSHAIR_COLOR = "#ffffff"
CROSSHAIR_HALO = "#000000"
RING_COLOR = "#ffffff"
# ---------------------------------------------------------------------------------


class Eyedropper(QWidget):
    """Full-screen overlay over a snapshot of the screen, with a magnifier loupe.

    It has to cover the screen: a small always-on-top window only gets mouse events
    while the pointer is over it, which leaves the rest of the desktop unpickable.
    Click takes the colour, right-click or Esc cancels.
    """

    picked = pyqtSignal(QColor)
    cancelled = pyqtSignal()
    hovered = pyqtSignal(QColor)

    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        self.shot = self.screen.grabWindow(0)
        self.image = self.shot.toImage()
        self.ratio = self.shot.devicePixelRatio() or 1.0
        self.origin = self.screen.geometry().topLeft()
        self.setGeometry(self.screen.geometry())
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.setMouseTracking(True)
        self.cursor_pos = QCursor.pos() - self.origin
        self.color = self.color_at(self.cursor_pos)
        self.palette_colors = []  # Filled by the app with Primary..Dark for the colour under the cursor.

    def set_palette(self, colors):
        self.palette_colors = list(colors)  # Same values the app's swatch rows show.
        self.update()

    def color_at(self, point):
        # The grab is in device pixels; widget coordinates are logical.
        x = min(max(int(point.x() * self.ratio), 0), self.image.width() - 1)
        y = min(max(int(point.y() * self.ratio), 0), self.image.height() - 1)
        return QColor(self.image.pixelColor(x, y))

    def glass_width(self):
        return LOUPE_ZOOM * LOUPE_SPAN

    def block_width(self):
        return max(self.glass_width(), BAR_WIDTH) if SHOW_HEX_BAR or SHOW_PALETTE_STRIP else self.glass_width()

    def block_height(self):
        return (BAR_HEIGHT if SHOW_HEX_BAR else 0) + (BAR_HEIGHT if SHOW_PALETTE_STRIP else 0)

    def overhang(self):
        return max(0.0, (self.block_width() - self.glass_width()) / 2)  # Centred block sticks out this much per side.

    def hex_font(self, text, available):
        font = QFont(self.font().family(), HEX_FONT_POINT, QFont.Weight.Bold)
        while font.pointSize() > 3 and QFontMetrics(font).horizontalAdvance(text) > available:
            font.setPointSize(font.pointSize() - 1)  # Keep the hex inside the bar on larger fonts/DPI.
        return font

    def loupe_rect(self):
        width = self.glass_width()
        height = width + self.block_height()
        over = self.overhang()
        x = min(max(self.cursor_pos.x() + LOUPE_OFFSET.x(), over), self.width() - width - over)
        y = min(max(self.cursor_pos.y() + LOUPE_OFFSET.y(), 0), self.height() - height)
        return QPointF(x, y), QSizeF(width, height)

    def paintEvent(self, event):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.shot)

        cross_x, cross_y = self.cursor_pos.x(), self.cursor_pos.y()
        if CROSSHAIR_HALO:
            p.setPen(QPen(QColor(CROSSHAIR_HALO), 3))  # Dark halo so the crosshair reads on any colour.
            p.drawLine(cross_x - CROSSHAIR_ARM, cross_y, cross_x + CROSSHAIR_ARM, cross_y)
            p.drawLine(cross_x, cross_y - CROSSHAIR_ARM, cross_x, cross_y + CROSSHAIR_ARM)
        p.setPen(QPen(QColor(CROSSHAIR_COLOR), 1))
        p.drawLine(cross_x - CROSSHAIR_ARM, cross_y, cross_x + CROSSHAIR_ARM, cross_y)
        p.drawLine(cross_x, cross_y - CROSSHAIR_ARM, cross_x, cross_y + CROSSHAIR_ARM)

        top_left, size = self.loupe_rect()
        glass = QRectF(top_left, QSizeF(size.width(), LOUPE_ZOOM * LOUPE_SPAN))
        clip = QPainterPath()
        clip.addRoundedRect(glass, LOUPE_RADIUS, LOUPE_RADIUS)
        p.save()
        p.setClipPath(clip)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        half = LOUPE_SPAN / 2
        source = QRectF(self.cursor_pos.x() - half, self.cursor_pos.y() - half, LOUPE_SPAN, LOUPE_SPAN)
        source = QRectF(source.x() * self.ratio, source.y() * self.ratio,
                        source.width() * self.ratio, source.height() * self.ratio)
        p.drawImage(glass, self.image, source)
        p.restore()

        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        centre = glass.center()
        radius = LOUPE_ZOOM * 1.5
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QColor(RING_COLOR))
        p.drawEllipse(centre, radius, radius)
        p.setPen(QColor(0, 0, 0, 200))
        p.drawEllipse(centre, radius + 1, radius + 1)
        p.setPen(QColor(255, 255, 255, 90))
        p.drawRoundedRect(glass, LOUPE_RADIUS, LOUPE_RADIUS)

        if not self.block_height():
            return
        block = QRectF(top_left.x() - self.overhang(), glass.bottom(), self.block_width(), self.block_height())
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(BAR_COLOR))
        p.setOpacity(BAR_OPACITY / 255)
        p.drawRoundedRect(block, BAR_RADIUS, BAR_RADIUS)
        p.setOpacity(1.0)

        if SHOW_HEX_BAR:
            self.draw_hex_bar(p, QRectF(block.left(), block.top(), block.width(), BAR_HEIGHT))
        if SHOW_PALETTE_STRIP:
            self.draw_palette_strip(p, QRectF(block.left(), block.bottom() - BAR_HEIGHT, block.width(), BAR_HEIGHT))

    def draw_hex_bar(self, p, bar):
        left = bar.left() + BAR_PADDING
        if SWATCH_SIZE:
            p.setBrush(self.color)
            p.drawRoundedRect(QRectF(left, bar.center().y() - SWATCH_SIZE / 2, SWATCH_SIZE, SWATCH_SIZE),
                              SWATCH_RADIUS, SWATCH_RADIUS)
            left += SWATCH_SIZE + SWATCH_GAP
        text = self.color.name().upper()
        p.setFont(self.hex_font(text, bar.right() - BAR_PADDING - left))
        p.setPen(QColor(HEX_TEXT_COLOR))
        p.drawText(QRectF(left, bar.top(), bar.right() - BAR_PADDING - left, bar.height()),
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)

    def draw_palette_strip(self, p, row):
        count = len(self.palette_colors)
        x = row.center().x() - (count * STRIP_CHIP_SIZE + max(0, count - 1) * STRIP_CHIP_GAP) / 2
        p.setPen(QPen(QColor(STRIP_CHIP_BORDER), 1))
        for color in self.palette_colors:
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x, row.center().y() - STRIP_CHIP_SIZE / 2, STRIP_CHIP_SIZE, STRIP_CHIP_SIZE),
                              STRIP_CHIP_RADIUS, STRIP_CHIP_RADIUS)
            x += STRIP_CHIP_SIZE + STRIP_CHIP_GAP

    def mouseMoveEvent(self, event):
        self.cursor_pos = event.position().toPoint()
        color = self.color_at(self.cursor_pos)
        if color.isValid() and color != self.color:
            self.color = color
            self.hovered.emit(color)  # Let the palette show what a click would pick.
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.picked.emit(self.color_at(event.position().toPoint()))
        else:
            self.cancelled.emit()
        self.close()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            self.close()
