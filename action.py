"""
Physics Visualizer — Unified Launcher
======================================
Classical Action Visualizer  +  Quantum Path Integral Visualizer
Single executable with a styled home screen and back navigation.

Dependencies:
    pip install PySide6 matplotlib numpy scipy Pillow
"""

import sys
import math
import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QCheckBox, QFrame, QGroupBox, QSlider, QGraphicsView,
    QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem,
    QGraphicsPathItem, QGraphicsPolygonItem, QGraphicsTextItem,
    QGraphicsRectItem, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF, QSize
from PySide6.QtGui import (
    QColor, QPalette, QFont, QFontMetrics, QPainter, QPen, QBrush,
    QPainterPath, QPainterPathStroker, QPolygonF, QImage, QPixmap,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib import rcParams

# ═══════════════════════════════════════════════════════════════════════════════
#  GLOBAL THEME  (shared across both tools)
# ═══════════════════════════════════════════════════════════════════════════════

DARK_PALETTE = {
    "bg": "#1a1c20", "panel": "#22252b", "border": "#3a3f48",
    "accent": "#6fa8d6", "accent2": "#d98a82", "accent3": "#6db87a",
    "accent4": "#c9a84c", "accent5": "#a98ecf",
    "text": "#d8dce4", "text_dim": "#9aa0ab",
    "grid": "#2c3038", "plot_bg": "#1a1c20",
    "el_path": "#6fa8d6", "user_conn": "#d98a82", "point": "#d98a82",
    "table_head": "#272b32", "table_even": "#22252b", "table_odd": "#1a1c20",
    "table_sum": "#1e2e22", "table_sel": "#2e2a18",
    # quantum colours
    "q_source": "#4db26e", "q_dest": "#c85858", "q_path": "#6a7494",
    "q_phasor": "#7684a2", "q_classical": "#58a8d2", "q_closest": "#bcc3d7",
    "q_resultant": "#d4bc58", "q_phasor_bg": "#2a3044", "q_circle": "#485876",
    "q_dot_outline": "#bcc3d7", "q_eq": "#8ab2da",
    "q_slit_wall": "#78809e", "q_slit_path": "#50a0c8",
    "q_slit_screen": "#58a878", "q_intensity": "#d4bc58",
    "q_btn_slit": "#af8028",
}

LIGHT_PALETTE = {
    "bg": "#e8e6e1", "panel": "#f0ede8", "border": "#b8b4ad",
    "accent": "#2a6496", "accent2": "#8b3a2a", "accent3": "#2e6b3e",
    "accent4": "#7a5200", "accent5": "#5b3d8a",
    "text": "#2c2926", "text_dim": "#5a5550",
    "grid": "#ccc9c3", "plot_bg": "#ede9e3",
    "el_path": "#2a6496", "user_conn": "#8b3a2a", "point": "#8b3a2a",
    "table_head": "#d8d4cd", "table_even": "#f0ede8", "table_odd": "#e8e6e1",
    "table_sum": "#cce0d0", "table_sel": "#e8ddb8",
    "q_source": "#2a7648", "q_dest": "#9e3a34", "q_path": "#5a5548",
    "q_phasor": "#48443c", "q_classical": "#266898", "q_closest": "#37322c",
    "q_resultant": "#8a6212", "q_phasor_bg": "#cdcabe", "q_circle": "#6c6458",
    "q_dot_outline": "#2c2926", "q_eq": "#344e8e",
    "q_slit_wall": "#504b41", "q_slit_path": "#266898",
    "q_slit_screen": "#2a7648", "q_intensity": "#8a6212",
    "q_btn_slit": "#9b6c12",
}

C: dict = {}
_DARK_MODE = True


def apply_theme(dark: bool) -> None:
    global _DARK_MODE
    _DARK_MODE = dark
    src = DARK_PALETTE if dark else LIGHT_PALETTE
    C.clear(); C.update(src)
    rcParams.update({
        "figure.facecolor": C["plot_bg"], "axes.facecolor": C["plot_bg"],
        "axes.edgecolor": C["border"], "axes.labelcolor": C["text_dim"],
        "axes.titlecolor": C["text"], "axes.titlesize": 13,
        "axes.labelsize": 12, "axes.labelweight": "bold",
        "axes.titleweight": "bold",
        "xtick.color": C["text"], "ytick.color": C["text"],
        "xtick.labelsize": 11, "ytick.labelsize": 11,
        "grid.color": C["grid"], "grid.linewidth": 0.6,
        "legend.facecolor": C["panel"], "legend.edgecolor": C["border"],
        "legend.labelcolor": C["text"], "legend.fontsize": 11,
        "text.color": C["text"], "font.family": "monospace",
    })


apply_theme(dark=True)


# ───────────────────────────────────────────────────────── shared style helpers
def _make_hline() -> QFrame:
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet(f"background:{C['border']};max-height:1px;"); return f


def _readout_style(colour=None):
    col = colour or C["accent"]
    return (f"QLabel{{color:{col};font-family:'Courier New',monospace;"
            f"font-size:18px;font-weight:bold;background:{C['panel']};"
            f"border:1px solid {C['border']};border-radius:4px;padding:6px 14px;}}")


def _combo_style():
    return (f"QComboBox{{background:{C['panel']};color:{C['text']};"
            f"border:1px solid {C['border']};border-radius:4px;"
            f"padding:5px 10px;font-family:'Courier New',monospace;font-size:14px;"
            f"font-weight:bold;min-width:180px;}}"
            f"QComboBox::drop-down{{border:none;}}"
            f"QComboBox QAbstractItemView{{background:{C['panel']};color:{C['text']};"
            f"selection-background-color:{C['accent']};font-weight:bold;font-size:14px;}}")


def _checkbox_style():
    return (f"QCheckBox{{color:{C['text']};font-family:'Courier New',monospace;"
            f"font-size:13px;font-weight:bold;spacing:6px;}}"
            f"QCheckBox::indicator{{width:16px;height:16px;border:1px solid {C['border']};"
            f"border-radius:3px;background:{C['panel']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent']};border-color:{C['accent']};}}")


def _btn_style(fg=None, bg=None):
    f = fg or C["accent2"]; b = bg or C["panel"]
    return (f"QPushButton{{background:{b};color:{f};border:1px solid {f};"
            f"border-radius:4px;font-family:'Courier New',monospace;"
            f"font-size:13px;font-weight:bold;padding:6px 16px;}}"
            f"QPushButton:hover{{background:{f};color:{b};}}")


def _groupbox_style():
    return (f"QGroupBox{{color:{C['text']};font-family:'Courier New',monospace;"
            f"font-size:13px;font-weight:bold;border:1px solid {C['border']};"
            f"border-radius:6px;margin-top:10px;padding-top:6px;}}"
            f"QGroupBox::title{{subcontrol-origin:margin;left:10px;padding:0 4px;"
            f"color:{C['text']};font-weight:bold;}}")


# ═══════════════════════════════════════════════════════════════════════════════
#  ██  HOME SCREEN
# ═══════════════════════════════════════════════════════════════════════════════

class HomeScreen(QWidget):
    def __init__(self, on_classical, on_quantum):
        super().__init__()
        self._on_classical = on_classical
        self._on_quantum   = on_quantum
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(60, 60, 60, 60)
        root.setSpacing(0)

        # ── header ─────────────────────────────────────────────────────────────
        hdr = QLabel("PHYSICS VISUALIZER")
        hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hdr.setStyleSheet(
            f"color:{C['accent']};font-family:'Courier New',monospace;"
            f"font-size:32px;font-weight:bold;letter-spacing:6px;"
        )
        root.addWidget(hdr)

        sub = QLabel("Select a simulation to begin")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet(
            f"color:{C['text_dim']};font-family:'Courier New',monospace;"
            f"font-size:14px;letter-spacing:2px;margin-bottom:50px;"
        )
        root.addWidget(sub)
        root.addSpacing(48)

        # ── card row ───────────────────────────────────────────────────────────
        cards = QHBoxLayout(); cards.setSpacing(40)
        cards.addStretch()
        cards.addWidget(self._card(
            "CLASSICAL\nMECHANICS",
            "Euler-Lagrange equations\nPrinciple of Stationary Action\n\n"
            "• Place waypoints in phase space\n"
            "• Watch the EL path update live\n"
            "• Segment energy table\n"
            "• 2 potentials: Free · Gravity (adjustable g)\n• Variable g slider for gravity potential",
            C["accent3"], self._on_classical,
        ))
        cards.addWidget(self._card(
            "QUANTUM\nMECHANICS",
            "Feynman Path Integral  K = Σ e^(iS/ℏ)\nDouble-Slit Experiment\n\n"
            "• Draggable source & destination\n"
            "• Phasor chains for all paths\n"
            "• Double-slit with N slits / planes\n"
            "• Sinc diffraction + interference",
            C["accent"], self._on_quantum,
        ))
        cards.addStretch()
        root.addLayout(cards)
        root.addStretch()

        # ── footer hint ────────────────────────────────────────────────────────
        foot = QLabel("Use the ← Back button in any tool to return here")
        foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        foot.setStyleSheet(
            f"color:{C['text_dim']};font-family:'Courier New',monospace;font-size:11px;"
        )
        root.addWidget(foot)

    def _card(self, title: str, body: str, accent: str, callback) -> QWidget:
        w = QWidget()
        w.setFixedSize(400, 380)
        w.setStyleSheet(
            f"background:{C['panel']};border:2px solid {accent};"
            f"border-radius:12px;"
        )
        lay = QVBoxLayout(w); lay.setContentsMargins(28, 28, 28, 28); lay.setSpacing(16)

        t = QLabel(title)
        t.setStyleSheet(
            f"color:{accent};font-family:'Courier New',monospace;"
            f"font-size:22px;font-weight:bold;letter-spacing:2px;"
            f"border:none;background:transparent;"
        )
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{accent};max-height:1px;border:none;")
        lay.addWidget(sep)

        b = QLabel(body)
        b.setStyleSheet(
            f"color:{C['text']};font-family:'Courier New',monospace;"
            f"font-size:12px;border:none;background:transparent;"
        )
        b.setWordWrap(True); b.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        lay.addWidget(b, 1)

        btn = QPushButton("OPEN  →")
        btn.setFixedHeight(44)
        btn.setStyleSheet(
            f"QPushButton{{background:{accent};color:{C['bg']};"
            f"border:none;border-radius:6px;font-family:'Courier New',monospace;"
            f"font-size:14px;font-weight:bold;letter-spacing:1px;}}"
            f"QPushButton:hover{{background:{C['bg']};color:{accent};"
            f"border:2px solid {accent};}}"
        )
        btn.clicked.connect(callback)
        lay.addWidget(btn)
        return w

    def refresh_styles(self):
        """Called after theme change to rebuild."""
        # Clear and rebuild
        for i in reversed(range(self.layout().count())):
            item = self.layout().itemAt(i)
            if item.widget(): item.widget().deleteLater()
            elif item.layout():
                for j in reversed(range(item.layout().count())):
                    sub = item.layout().itemAt(j)
                    if sub.widget(): sub.widget().deleteLater()
        QWidget().setLayout(self.layout())
        self._build()


# ═══════════════════════════════════════════════════════════════════════════════
#  ██  CLASSICAL ACTION VISUALIZER
# ═══════════════════════════════════════════════════════════════════════════════

def gravitational_potential(y, g=9.8):  return g * y
def gravitational_derivative(y, g=9.8): return np.ones_like(y) * g
def free_potential(y):           return np.zeros_like(y)
def free_derivative(y):          return np.zeros_like(y)

# g is stored as a module-level mutable so potential lambdas can read it
_gravity_g = 9.8

def _grav_pot(y):  return _gravity_g * y
def _grav_deriv(y): return np.ones_like(y) * _gravity_g

POTENTIALS = {
    "Free      V=0":  (free_potential,  free_derivative),
    "Gravity   mgx":  (_grav_pot,       _grav_deriv),
}


def el_free(t0, t1, x0, x1, t):
    tau = (t - t0) / (t1 - t0)
    return t, x0 + (x1 - x0) * tau, "analytic (linear)"


def el_gravitational(t0, t1, x0, x1, t):
    g = _gravity_g; dt = t1 - t0
    v0 = (x1 - x0 + 0.5 * g * dt ** 2) / dt
    tau = t - t0
    return t, x0 + v0 * tau - 0.5 * g * tau ** 2, f"analytic (projectile, g={g:.2f})"


EL_SOLVERS = {
    "Free      V=0":  el_free,
    "Gravity   mgx":  el_gravitational,
}
CLOSEST_PATH_MIN_POINTS = 5


def action_integral(xs, ys, potential_func):
    dx = np.diff(xs); dy = np.diff(ys); dt = dx.copy(); dt[dt == 0] = 1e-12
    kin = 0.5 * (dy / dt) ** 2
    pot = potential_func(0.5 * (ys[:-1] + ys[1:]))
    return float(np.sum((kin - pot) * dt)), kin, pot, kin + pot


class ClassicalWidget(QWidget):
    def __init__(self, on_back):
        super().__init__()
        self._on_back = on_back
        self.xs: list = []; self.ys: list = []
        self._drag_index = None; self._drag_offset = (0, 0)
        self._selected_segment = None; self._hover_index = None
        self._panning = False; self._pan_start = None
        self._is_dragging = False; self._drag_bg = None; self._drag_artist = None
        self.closest_delta = self.closest_action_value = None
        self.closest_xs = self.closest_ys = None
        self._last_endpoints = None; self._table_cells = {}; self._n_data_rows = 0
        self._pending_update = False
        self._update_timer = QTimer(); self._update_timer.setInterval(16)
        self._update_timer.setSingleShot(True)
        self._update_timer.timeout.connect(self._do_update)
        self._build()

    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(12, 12, 12, 12); root.setSpacing(8)

        # ── top bar ───────────────────────────────────────────────────────────
        top = QHBoxLayout()
        self._back_btn = QPushButton("← Home")
        self._back_btn.setFixedWidth(110)
        self._back_btn.clicked.connect(self._on_back)
        top.addWidget(self._back_btn)
        top.addSpacing(12)

        self.title_lbl = QLabel("CLASSICAL ACTION VISUALIZER")
        self.sub_lbl   = QLabel("Euler-Lagrange  ·  Principle of Stationary Action")
        top.addWidget(self.title_lbl); top.addStretch(); top.addWidget(self.sub_lbl)
        root.addLayout(top)
        root.addWidget(_make_hline())

        # ── main row ──────────────────────────────────────────────────────────
        main = QHBoxLayout(); main.setSpacing(10)
        left = QVBoxLayout(); left.setSpacing(4)
        self.potential_banner = QLabel("Potential:  Free      V=0")
        self.potential_banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.potential_banner.setFixedHeight(38)
        left.addWidget(self.potential_banner)

        self.fig_points = Figure(figsize=(6, 5), tight_layout=True)
        self.canvas_points = FigureCanvas(self.fig_points)
        self.ax_points = self.fig_points.add_subplot(111)
        self._init_scatter_axes()
        left.addWidget(self.canvas_points)
        main.addLayout(left, stretch=3)

        sidebar = QVBoxLayout(); sidebar.setSpacing(8)
        self.tbl_box = QGroupBox("ENERGY  PER  SEGMENT")
        tbl_layout   = QVBoxLayout(self.tbl_box); tbl_layout.setContentsMargins(2, 2, 2, 2)
        self.fig_table    = Figure(figsize=(3.8, 5.0), tight_layout=True)
        self.canvas_table = FigureCanvas(self.fig_table)
        self.ax_table     = self.fig_table.add_subplot(111); self.ax_table.axis("off")
        tbl_layout.addWidget(self.canvas_table); sidebar.addWidget(self.tbl_box)

        self.ro_box = QGroupBox("READOUTS")
        ro_layout   = QVBoxLayout(self.ro_box); ro_layout.setSpacing(8)

        def _ro(lbl_txt):
            row = QHBoxLayout(); lbl = QLabel(lbl_txt); val = QLabel("—")
            val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(lbl); row.addStretch(); row.addWidget(val); return row, lbl, val

        r1, self._ro_lbl1, self.lbl_action = _ro("Action  S")
        r2, self._ro_lbl2, self.lbl_el     = _ro("EL minimum")
        for r in (r1, r2): ro_layout.addLayout(r)
        self.lbl_method = QLabel("method: —")
        ro_layout.addWidget(self.lbl_method)
        self._legend_labels = []
        for txt, key in [
            ("━━  user path", "user_conn"),
            ("╌╌  EL min-action path", "el_path"),
            (f"━━  closest-ever  (≥{CLOSEST_PATH_MIN_POINTS} pts)", "accent5"),
            ("━━  selected segment", "accent4"),
        ]:
            lbl = QLabel(txt); ro_layout.addWidget(lbl)
            self._legend_labels.append((lbl, key))
        sidebar.addWidget(self.ro_box); sidebar.addStretch()
        main.addLayout(sidebar, stretch=1)
        root.addLayout(main)
        root.addWidget(_make_hline())

        # ── controls ──────────────────────────────────────────────────────────
        ctrl = QHBoxLayout(); ctrl.setSpacing(16)
        self.show_connections_checkbox = QCheckBox("Connections")
        self.show_connections_checkbox.setChecked(True)
        self.show_connections_checkbox.stateChanged.connect(self._request_update)
        self.show_min_action_checkbox  = QCheckBox("EL Path")
        self.show_min_action_checkbox.setChecked(True)
        self.show_min_action_checkbox.stateChanged.connect(self._request_update)
        self._pot_lbl = QLabel("Potential:")
        self.potential_selector = QComboBox()
        self.potential_selector.addItems(list(POTENTIALS.keys()))
        self.potential_selector.setCurrentText("Free      V=0")
        self.potential_selector.currentTextChanged.connect(self._on_potential_changed)

        # Gravity slider — shown only when Gravity is selected
        self._grav_widget = QWidget()
        grav_row = QHBoxLayout(self._grav_widget); grav_row.setContentsMargins(0,0,0,0); grav_row.setSpacing(4)
        self._grav_lbl = QLabel("g = -9.80")
        self._grav_lbl.setFixedWidth(90)
        self._grav_slider = QSlider(Qt.Orientation.Horizontal)
        self._grav_slider.setRange(-200, 200)   # -20.0 .. +20.0 in tenths
        self._grav_slider.setValue(-98)          # default -9.8
        self._grav_slider.setFixedWidth(130)
        self._grav_slider.valueChanged.connect(self._on_gravity_changed)
        grav_row.addWidget(self._grav_lbl); grav_row.addWidget(self._grav_slider)
        self._grav_widget.setVisible(False)

        self.clear_button = QPushButton("✕  Clear"); self.clear_button.clicked.connect(self.clear_points)
        self.zoom_button  = QPushButton("⊙  Fit View"); self.zoom_button.clicked.connect(self.zoom_to_fit)
        self._hint_lbl = QLabel(
            "Left-click: add  |  Right-click: remove any point (2 pts = clear all)  |  Drag: move  |  Scroll: zoom  |  Middle-drag: pan"
        )
        for w in (self.show_connections_checkbox, self.show_min_action_checkbox,
                  self._pot_lbl, self.potential_selector, self._grav_widget,
                  self.clear_button, self.zoom_button):
            ctrl.addWidget(w)
        ctrl.addStretch(); ctrl.addWidget(self._hint_lbl)
        root.addLayout(ctrl)

        # events
        self.canvas_points.mpl_connect('button_press_event',   self.on_press)
        self.canvas_points.mpl_connect('button_release_event', self.on_release)
        self.canvas_points.mpl_connect('motion_notify_event',  self.on_motion)
        self.canvas_points.mpl_connect('scroll_event',         self.on_scroll)
        self.canvas_table.mpl_connect('button_press_event',    self.on_table_click)

        self.apply_styles()
        self._request_update()

    def _on_potential_changed(self, text):
        is_grav = "Gravity" in text
        self._grav_widget.setVisible(is_grav)
        self._update_potential_banner(text)
        self._request_update()

    def _on_gravity_changed(self, val):
        global _gravity_g
        _gravity_g = val / 10.0
        self._grav_lbl.setText(f"g = {_gravity_g:+.2f}")
        self._request_update()

    def _update_potential_banner(self, text=None):
        pot = text or self.potential_selector.currentText()
        label_text = f"Potential:  {pot.strip()}"
        self.potential_banner.setText(label_text)
        available_w = max(self.potential_banner.width() - 20, 800)
        target_h = min(self.potential_banner.height() - 4, 34)
        for pt in range(target_h, 6, -1):
            f = QFont("Courier New"); f.setPixelSize(pt); f.setBold(True)
            if QFontMetrics(f).horizontalAdvance(label_text) <= available_w:
                self.potential_banner.setFont(f); break

    def apply_styles(self):
        self.setStyleSheet(f"background:{C['bg']};")
        self._back_btn.setStyleSheet(_btn_style(C["accent"], C["panel"]))
        self.title_lbl.setStyleSheet(
            f"color:{C['accent']};font-family:'Courier New',monospace;font-size:17px;font-weight:bold;letter-spacing:3px;")
        self.sub_lbl.setStyleSheet(
            f"color:{C['text']};font-family:'Courier New',monospace;font-size:12px;font-weight:bold;letter-spacing:2px;")
        self.tbl_box.setStyleSheet(_groupbox_style()); self.ro_box.setStyleSheet(_groupbox_style())
        for v in (self.lbl_action, self.lbl_el): v.setStyleSheet(_readout_style())
        for l in (self._ro_lbl1, self._ro_lbl2):
            l.setStyleSheet(f"color:{C['text']};font-family:'Courier New',monospace;font-size:18px;font-weight:bold;")
        self.lbl_method.setStyleSheet(
            f"color:{C['text']};font-family:'Courier New',monospace;font-size:12px;font-weight:bold;font-style:italic;")
        for lbl, key in self._legend_labels:
            lbl.setStyleSheet(f"color:{C[key]};font-family:'Courier New',monospace;font-size:15px;font-weight:bold;")
        cbx = _checkbox_style()
        self.show_connections_checkbox.setStyleSheet(cbx)
        self.show_min_action_checkbox.setStyleSheet(cbx)
        self._pot_lbl.setStyleSheet(f"color:{C['text']};font-family:'Courier New',monospace;font-size:13px;font-weight:bold;")
        self.potential_selector.setStyleSheet(_combo_style())
        self.clear_button.setStyleSheet(_btn_style())
        self.zoom_button.setStyleSheet(_btn_style(C["accent"], C["panel"]))
        self._grav_lbl.setStyleSheet(f"color:{C['accent4']};font-family:'Courier New',monospace;font-size:13px;font-weight:bold;")
        self._grav_slider.setStyleSheet(
            f"QSlider::groove:horizontal{{background:{C['border']};height:6px;border-radius:3px;}}"
            f"QSlider::handle:horizontal{{background:{C['accent4']};width:14px;margin:-4px 0;border-radius:7px;}}"
        )
        self.canvas_points.setStyleSheet(f"border:1px solid {C['border']};border-radius:6px;")
        self._hint_lbl.setStyleSheet(f"color:{C['text']};font-family:'Courier New',monospace;font-size:11px;font-weight:bold;")
        self.potential_banner.setStyleSheet(
            f"color:{C['accent4']};font-family:'Courier New',monospace;font-weight:bold;"
            f"background:{C['panel']};border:1px solid {C['border']};border-radius:5px;padding:0px 8px;")
        self._update_potential_banner()

    def resizeEvent(self, e): super().resizeEvent(e); self._update_potential_banner()

    def _request_update(self, *_): 
        self._pending_update = True
        if not self._update_timer.isActive(): self._update_timer.start()

    def _do_update(self):
        if self._pending_update: self._pending_update = False; self.update_visuals()

    def _init_scatter_axes(self):
        ax = self.ax_points; ax.set_facecolor(C["plot_bg"])
        ax.set_title("PHASE SPACE  —  click to place waypoints", pad=8)
        ax.set_xlabel("time  t", labelpad=6); ax.set_ylabel("position  x", labelpad=6)
        ax.grid(True); ax.set_xlim(-5, 5); ax.set_ylim(-5, 5)
        for sp in ax.spines.values(): sp.set_edgecolor(C["border"])

    def on_table_click(self, event):
        if not self._table_cells or self._n_data_rows == 0: return
        renderer = self.canvas_table.get_renderer()
        for (ri, _), cell in self._table_cells.items():
            if ri < 1 or ri > self._n_data_rows: continue
            if cell.get_window_extent(renderer).contains(event.x, event.y):
                seg = ri - 1
                self._selected_segment = None if self._selected_segment == seg else seg
                self._request_update(); return

    def on_press(self, event):
        if event.inaxes != self.ax_points: return
        if event.button == 1:
            idx = self._closest_point_index(event)
            if idx is not None:
                self._drag_index = idx; self._is_dragging = False
                self._drag_offset = (self.xs[idx] - event.xdata, self.ys[idx] - event.ydata)
                self.canvas_points.draw()
                self._drag_bg = self.canvas_points.copy_from_bbox(self.fig_points.bbox)
                ep = set()
                if len(self.xs) >= 2: si = np.argsort(self.xs); ep = {int(si[0]), int(si[-1])}
                col = C["accent3"] if idx in ep else C["point"]
                self._drag_artist, = self.ax_points.plot(
                    self.xs[idx], self.ys[idx], marker="o", markersize=13,
                    markerfacecolor=col, markeredgecolor=C["bg"], markeredgewidth=2,
                    ls="none", animated=True, zorder=10)
                return
            if event.xdata is not None:
                self.xs.append(float(event.xdata)); self.ys.append(float(event.ydata))
        elif event.button == 2:
            self._panning = True
            self._pan_start = (event.x, event.y, self.ax_points.get_xlim(), self.ax_points.get_ylim())
        elif event.button == 3:
            idx = self._closest_point_index(event)
            if idx is not None:
                if len(self.xs) <= 2:
                    # Only 2 (or 1) points left — clear everything
                    self.xs.clear(); self.ys.clear()
                    self.closest_delta = self.closest_action_value = None
                    self.closest_xs = self.closest_ys = None
                    self._last_endpoints = None
                else:
                    # 3+ points: always allow removal, even of endpoints
                    del self.xs[idx]; del self.ys[idx]
        self._selected_segment = None; self._request_update()

    def on_release(self, event):
        was = self._is_dragging; self._drag_index = None; self._is_dragging = False
        self._panning = False; self._drag_bg = None
        if self._drag_artist: self._drag_artist.remove(); self._drag_artist = None
        if was: self._request_update()

    def on_motion(self, event):
        if event.inaxes != self.ax_points: return
        if self._panning and self._pan_start:
            x0, y0, xlim, ylim = self._pan_start
            inv = self.ax_points.transData.inverted()
            x0d, y0d = inv.transform((x0, y0)); xcd, ycd = inv.transform((event.x, event.y))
            dx = xcd - x0d; dy = ycd - y0d
            self.ax_points.set_xlim(xlim[0] - dx, xlim[1] - dx)
            self.ax_points.set_ylim(ylim[0] - dy, ylim[1] - dy)
            self.canvas_points.draw_idle(); return
        if self._drag_index is not None:
            if event.xdata is None: return
            self._is_dragging = True
            dx, dy = self._drag_offset
            self.xs[self._drag_index] = float(event.xdata + dx)
            self.ys[self._drag_index] = float(event.ydata + dy)
            if self._drag_bg and self._drag_artist:
                self.canvas_points.restore_region(self._drag_bg)
                self._drag_artist.set_data([self.xs[self._drag_index]], [self.ys[self._drag_index]])
                self.ax_points.draw_artist(self._drag_artist)
                self.canvas_points.blit(self.fig_points.bbox)
            self._update_readouts_only(); return
        new_hover = self._closest_point_index(event)
        if new_hover != self._hover_index:
            self._hover_index = new_hover; self.canvas_points.draw_idle()

    def _update_readouts_only(self):
        if len(self.xs) < 2: return
        pf, _ = POTENTIALS[self.potential_selector.currentText()]
        xs_s, ys_s = self._sorted_path()
        action, *_ = action_integral(xs_s, ys_s, pf)
        self.lbl_action.setText(f"{action:+.6f}")
        try:
            el_val = float(self.lbl_el.text()); gap = abs(action - el_val)
            t_span = float(xs_s[-1] - xs_s[0])
            x_span = float(np.ptp(ys_s))
            kin_scale = 0.5 * x_span**2 / max(t_span, 1e-6)
            scale = max(abs(el_val), kin_scale, 1e-4)
            col = C["accent3"] if gap / scale < 0.05 else C["accent"]
            self.lbl_action.setStyleSheet(_readout_style(col))
        except ValueError: self.lbl_action.setStyleSheet(_readout_style())

    def on_scroll(self, event):
        scale = 0.9 if event.step > 0 else 1.1
        xlim = np.array(self.ax_points.get_xlim()); ylim = np.array(self.ax_points.get_ylim())
        xc = event.xdata if event.xdata else xlim.mean(); yc = event.ydata if event.ydata else ylim.mean()
        self.ax_points.set_xlim(xc + (xlim - xc) * scale); self.ax_points.set_ylim(yc + (ylim - yc) * scale)
        self.canvas_points.draw_idle()

    def clear_points(self):
        self.xs.clear(); self.ys.clear()
        self.closest_delta = self.closest_action_value = None
        self.closest_xs = self.closest_ys = None
        self._selected_segment = None; self._last_endpoints = None; self._request_update()

    def zoom_to_fit(self):
        """Reset view so all placed points (and the EL path) are visible."""
        if not self.xs:
            self.ax_points.set_xlim(-5, 5); self.ax_points.set_ylim(-5, 5)
            self.canvas_points.draw_idle(); return
        all_x = list(self.xs); all_y = list(self.ys)
        # include EL path extents if available
        try:
            t_el, x_el, _ = self._compute_el_path()
            if t_el is not None:
                all_x += list(t_el); all_y += list(x_el)
        except Exception:
            pass
        xmin, xmax = min(all_x), max(all_x)
        ymin, ymax = min(all_y), max(all_y)
        xpad = max((xmax - xmin) * 0.20, 0.6)
        ypad = max((ymax - ymin) * 0.20, 0.6)
        self.ax_points.set_xlim(xmin - xpad, xmax + xpad)
        self.ax_points.set_ylim(ymin - ypad, ymax + ypad)
        self.canvas_points.draw_idle()

    def _closest_point_index(self, event):
        if not self.xs: return None
        pts_data = np.column_stack([self.xs, self.ys])              # (N, 2)
        pts_px   = self.ax_points.transData.transform(pts_data)     # one batch call
        dx = pts_px[:, 0] - event.x
        dy = pts_px[:, 1] - event.y
        dists = np.sqrt(dx*dx + dy*dy)
        best_i = int(np.argmin(dists))
        return best_i if dists[best_i] < 12 else None

    def _is_endpoint(self, idx):
        if len(self.xs) < 2: return False
        si = np.argsort(self.xs); return idx == si[0] or idx == si[-1]

    def _sorted_path(self):
        xs = np.array(self.xs); ys = np.array(self.ys); o = np.argsort(xs); return xs[o], ys[o]

    def _endpoints(self):
        if len(self.xs) < 2: return None
        xs_s, ys_s = self._sorted_path()
        return float(xs_s[0]), float(xs_s[-1]), float(ys_s[0]), float(ys_s[-1])

    def _compute_el_path(self, N=300):
        if len(self.xs) < 2: return None, None, ""
        eps = self._endpoints()
        if eps is None: return None, None, ""
        t0, t1, x0, x1 = eps
        if abs(t1 - t0) < 1e-12: return None, None, "degenerate"
        t_dense = np.linspace(t0, t1, N)
        return EL_SOLVERS[self.potential_selector.currentText()](t0, t1, x0, x1, t_dense)

    def update_visuals(self):
        xlim = self.ax_points.get_xlim(); ylim = self.ax_points.get_ylim()
        self.ax_points.clear(); self._init_scatter_axes()
        self.ax_points.set_xlim(xlim); self.ax_points.set_ylim(ylim)
        pf, _ = POTENTIALS[self.potential_selector.currentText()]

        cur_eps = self._endpoints()
        if cur_eps != self._last_endpoints:
            self.closest_delta = self.closest_action_value = None
            self.closest_xs = self.closest_ys = None; self._last_endpoints = cur_eps

        xs_s = ys_s = None; ep_set = set()
        if len(self.xs) >= 2:
            xs_s, ys_s = self._sorted_path()
            oi = np.argsort(self.xs); ep_set = {int(oi[0]), int(oi[-1])}

        t_el = x_el = None; el_action = None; method = ""
        if len(self.xs) >= 2:
            t_el, x_el, method = self._compute_el_path()
            if t_el is not None:
                el_action, *_ = action_integral(t_el, x_el, pf)
                self.lbl_method.setText(f"method: {method}")
                if self.show_min_action_checkbox.isChecked():
                    self.ax_points.plot(t_el, x_el, color=C["el_path"], lw=2, ls="--",
                                        label="EL min-action path", zorder=3)
            else:
                self.lbl_method.setText(f"method: {method}")

        if self.show_min_action_checkbox.isChecked() and t_el is not None and xs_s is not None:
            self.ax_points.fill_between(t_el, x_el, np.interp(t_el, xs_s, ys_s),
                                        color=C["accent2"], alpha=0.08)

        if self.closest_xs is not None and len(self.xs) >= CLOSEST_PATH_MIN_POINTS:
            self.ax_points.plot(self.closest_xs, self.closest_ys,
                                color=C["accent5"], lw=1.8, alpha=0.5, label="closest-ever path", zorder=2)

        if xs_s is not None:
            n_seg = len(xs_s) - 1
            if self._selected_segment is not None and self._selected_segment >= n_seg:
                self._selected_segment = None
            if self.show_connections_checkbox.isChecked():
                for i in range(n_seg):
                    is_sel = (self._selected_segment == i)
                    self.ax_points.plot([xs_s[i], xs_s[i+1]], [ys_s[i], ys_s[i+1]],
                                        color=C["accent4"] if is_sel else C["user_conn"],
                                        lw=3.0 if is_sel else 1.4,
                                        alpha=1.0 if is_sel else 0.55, zorder=5 if is_sel else 2)
                    if is_sel:
                        self.ax_points.plot([xs_s[i], xs_s[i+1]], [ys_s[i], ys_s[i+1]],
                                            marker="o", markersize=9, markerfacecolor="none",
                                            markeredgecolor=C["accent4"], markeredgewidth=2,
                                            ls="none", zorder=7)

        if self.xs:
            for i, (x, y) in enumerate(zip(self.xs, self.ys)):
                is_end = i in ep_set
                sz = 110 if i == self._hover_index else (90 if is_end else 60)
                self.ax_points.scatter(x, y, s=sz,
                                       color=C["accent3"] if is_end else C["point"],
                                       edgecolors=C["bg"], linewidths=1.5, zorder=6)
            if xs_s is not None:
                for i, (x, y) in enumerate(zip(xs_s, ys_s)):
                    self.ax_points.annotate(str(i), (x, y), textcoords="offset points",
                                            xytext=(5, 5), fontsize=9, color=C["text_dim"],
                                            fontfamily="monospace")

        if len(self.xs) >= 2: self.ax_points.legend(loc="upper right", framealpha=0.8)

        kin_arr = pot_arr = energy_arr = np.array([]); action = 0.0
        if xs_s is not None:
            action, kin_arr, pot_arr, energy_arr = action_integral(xs_s, ys_s, pf)

        if xs_s is not None and el_action is not None:
            delta = abs(action - el_action)
            if self.closest_delta is None or delta < self.closest_delta:
                self.closest_delta = delta; self.closest_action_value = action
                self.closest_xs = xs_s.copy(); self.closest_ys = ys_s.copy()

        self.lbl_action.setText(f"{action:+.6f}")
        self.lbl_el.setText(f"{el_action:+.6f}" if el_action is not None else "—")
        if el_action is not None and xs_s is not None:
            gap = abs(action - el_action)
            # Scale: use the larger of |el_action| and the path's kinetic scale
            # (½ * Δx² / Δt) so threshold works even when el_action ≈ 0
            t_span = float(xs_s[-1] - xs_s[0])
            x_span = float(np.ptp(ys_s))
            kin_scale = 0.5 * x_span**2 / max(t_span, 1e-6)
            scale = max(abs(el_action), kin_scale, 1e-4)
            col = C["accent3"] if gap / scale < 0.05 else C["accent"]
            self.lbl_action.setStyleSheet(_readout_style(col))
        else:
            self.lbl_action.setStyleSheet(_readout_style())

        self.ax_table.clear(); self.ax_table.axis("off")
        self.fig_table.set_facecolor(C["plot_bg"])
        if kin_arr.size == 0:
            rows = [["—", "—", "—", "—"]]; row_bgs = [C["table_even"]]; self._n_data_rows = 0
        else:
            n_seg = len(kin_arr)
            rows = [[str(i+1), f"{k:+.4f}", f"{p:+.4f}", f"{e:+.4f}"]
                    for i, (k, p, e) in enumerate(zip(kin_arr, pot_arr, energy_arr))]
            rows.append(["μ", f"{np.mean(kin_arr):+.4f}", f"{np.mean(pot_arr):+.4f}", f"{np.mean(energy_arr):+.4f}"])
            self._n_data_rows = n_seg
            row_bgs = [C["table_sel"] if i == self._selected_segment
                       else (C["table_even"] if i % 2 == 0 else C["table_odd"])
                       for i in range(n_seg)] + [C["table_sum"]]

        tbl = self.ax_table.table(cellText=rows,
                                   colLabels=["#", "T  kinetic", "V  potential", "E  energy"],
                                   loc="center", cellLoc="center")
        tbl.auto_set_font_size(False); tbl.set_fontsize(11); tbl.scale(1, 1.7)
        self._table_cells = tbl.get_celld()
        for col in range(4):
            cell = tbl[0, col]; cell.set_facecolor(C["table_head"])
            cell.set_text_props(color=C["accent"], fontweight="bold", fontfamily="monospace")
            cell.set_edgecolor(C["border"])
        for ri, bg in enumerate(row_bgs):
            is_sum = ri == len(row_bgs) - 1 and kin_arr.size > 0
            is_sel = ri == self._selected_segment
            for col in range(4):
                cell = tbl[ri+1, col]; cell.set_facecolor(bg)
                cell.set_text_props(
                    color=C["accent4"] if is_sel else C["accent3"] if is_sum else C["text"],
                    fontfamily="monospace",
                    fontweight="bold" if (is_sel or is_sum) else "normal")
                cell.set_edgecolor(C["border"])
        self.canvas_table.draw_idle(); self.canvas_points.draw_idle()


# ═══════════════════════════════════════════════════════════════════════════════
#  ██  QUANTUM PATH INTEGRAL VISUALIZER
# ═══════════════════════════════════════════════════════════════════════════════

hbar = 1.0; T = 1.0; PIXELS_PER_UNIT = 120.0; GRAVITY_A = 2.5; PHASOR_RADIUS = 60


def _dist(a: QPointF, b: QPointF) -> float: return math.hypot(a.x()-b.x(), a.y()-b.y())
def _normalize_phase(p):
    while p > math.pi: p -= 2*math.pi
    while p < -math.pi: p += 2*math.pi
    return p

def _arrowhead(x1,y1,x2,y2,size=7):
    if math.hypot(x2-x1,y2-y1)<1e-6: return QPolygonF()
    angle=math.atan2(y2-y1,x2-x1); sp=math.pi/6
    p1=QPointF(x2-size*math.cos(angle-sp),y2-size*math.sin(angle-sp))
    p2=QPointF(x2-size*math.cos(angle+sp),y2-size*math.sin(angle+sp))
    return QPolygonF([QPointF(x2,y2),p1,p2])

def _q_color(key): return QColor(C[key])

def _compute_action_q(src, mid, dst, m, potential):
    L1=_dist(src,mid)/PIXELS_PER_UNIT; L2=_dist(mid,dst)/PIXELS_PER_UNIT; L=L1+L2
    if L<1e-10: return 0.0
    t1=T*L1/L; t2=T*L2/L; S=0.0
    if t1>1e-12: S+=0.5*m*(L1**2)/t1
    if t2>1e-12: S+=0.5*m*(L2**2)/t2
    if potential=="free": return S
    y_ref=(src.y()+dst.y())/2.0
    def sp(ya,yb,st): ya_p=-(ya-y_ref)/PIXELS_PER_UNIT; yb_p=-(yb-y_ref)/PIXELS_PER_UNIT; return -GRAVITY_A*(ya_p+yb_p)/2*st
    return S+sp(src.y(),mid.y(),t1)+sp(mid.y(),dst.y(),t2)

def _path_hue(rank, total=None):
    """Golden-angle hue sequence — maximally distinct, never wraps to pink."""
    h = int(((rank * 0.6180339887) % 1.0) * 330)
    c = QColor(); c.setHsv(h, 210, 230); return c


def _render_latex(fg: QColor, w=230) -> QPixmap:
    formula=(r"$K \;=\; \sum_n \exp\!\left(\dfrac{i \cdot \mathrm{Action}_n}{\hbar}\right)$")
    fig=plt.figure(figsize=(1,1)); fig.patch.set_alpha(0.0)
    fig.text(0.5,0.5,formula,fontsize=15,color=fg.name(),ha="center",va="center")
    buf=io.BytesIO(); fig.savefig(buf,format="png",bbox_inches="tight",dpi=150,transparent=True); plt.close(fig)
    buf.seek(0); pil=Image.open(buf).convert("RGBA"); pw,ph=pil.size
    qi=QImage(pil.tobytes("raw","RGBA"),pw,ph,QImage.Format.Format_RGBA8888)
    px=QPixmap.fromImage(qi)
    return px.scaledToWidth(w,Qt.TransformationMode.SmoothTransformation) if pw>w else px


class QDraggablePoint(QGraphicsEllipseItem):
    def __init__(self, x, y, color_key, callback=None):
        super().__init__(-9,-9,18,18)
        self._ck=color_key; self.callback=callback; self._refresh()
        self.setFlag(QGraphicsEllipseItem.GraphicsItemFlag.ItemIsMovable,True)
        self.setFlag(QGraphicsEllipseItem.GraphicsItemFlag.ItemSendsGeometryChanges,True)
        self.setPos(x,y); self.setZValue(20)
    def _refresh(self):
        self.setBrush(QBrush(_q_color(self._ck))); self.setPen(QPen(_q_color("q_dot_outline"),2))
    def apply_theme(self): self._refresh()
    def set_movable(self,v):
        self.setFlag(QGraphicsEllipseItem.GraphicsItemFlag.ItemIsMovable,v); self.setZValue(20 if v else 1)
    def itemChange(self,change,value):
        if change==QGraphicsEllipseItem.GraphicsItemChange.ItemPositionHasChanged and self.callback: self.callback()
        return super().itemChange(change,value)


class QClickablePath(QGraphicsPathItem):
    def __init__(self,idx,ctrl):
        super().__init__(); self.path_index=idx; self.ctrl=ctrl
        self.setAcceptHoverEvents(True); self.setZValue(10)
    def mousePressEvent(self,e):
        if not self.ctrl._path_sel_enabled: e.ignore(); return
        s=self.ctrl._selected_path_indices
        s.discard(self.path_index) if self.path_index in s else s.add(self.path_index)
        self.ctrl._update_paths(); e.accept()
    def shape(self):
        st=QPainterPathStroker(); st.setWidth(10); return st.createStroke(self.path())
    def hoverEnterEvent(self,e):
        if self.ctrl._path_sel_enabled: self.setPen(QPen(QColor(255,235,60),3))
    def hoverLeaveEvent(self,e):
        if self.ctrl._path_sel_enabled: self.ctrl._update_paths()


NUM_PATHS=41; PATH_SPREAD=145


class QuantumWidget(QWidget):
    def __init__(self, on_back):
        super().__init__()
        self._on_back = on_back
        self._mode = "path"
        self._mass = 1.0; self._potential = "free"
        self._show_classical = True; self._path_sel_enabled = False
        self._selected_path_indices: set = set()
        self._path_colors: dict = {}; self._color_rank: dict = {}
        self._next_color_rank: int = 0
        self._num_slits=2; self._num_planes=1
        self._detector_y: float = 0.5   # 0..1 fraction of scene height (0.5 = centre)
        self._diffraction_on: bool = False
        # Debounce: rapid button presses queue one rebuild after 30ms idle
        self._slit_rebuild_timer = QTimer(); self._slit_rebuild_timer.setSingleShot(True)
        self._slit_rebuild_timer.setInterval(30)
        self._slit_rebuild_timer.timeout.connect(self._rebuild_slit)
        self._build()
        self._initialized = True
        self._update_paths()

    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── top bar ───────────────────────────────────────────────────────────
        top_w = QWidget(); top_w.setFixedHeight(50)
        top = QHBoxLayout(top_w); top.setContentsMargins(12,6,12,6); top.setSpacing(12)
        self._back_btn = QPushButton("← Home"); self._back_btn.setFixedWidth(110)
        self._back_btn.clicked.connect(self._on_back)
        top.addWidget(self._back_btn)
        self._title_lbl = QLabel("QUANTUM PATH INTEGRAL VISUALIZER")
        top.addWidget(self._title_lbl); top.addStretch()

        self.path_mode_btn = QPushButton("⚛  Path Integral")
        self.path_mode_btn.clicked.connect(lambda: self._set_mode("path"))
        self.slit_mode_btn = QPushButton("〰  Double Slit")
        self.slit_mode_btn.clicked.connect(lambda: self._set_mode("slit"))
        top.addWidget(self.path_mode_btn); top.addWidget(self.slit_mode_btn)
        root.addWidget(top_w)

        # ── main area ─────────────────────────────────────────────────────────
        main = QHBoxLayout(); main.setSpacing(0); main.setContentsMargins(0,0,0,0)

        # stacked views
        self.view_stack = QStackedWidget()

        # PATH INTEGRAL view
        pi_w = QWidget(); pi_lay = QVBoxLayout(pi_w); pi_lay.setContentsMargins(0,0,0,0); pi_lay.setSpacing(0)
        self.diagram_scene = QGraphicsScene(0,0,1000,350)
        self.diagram_view = QGraphicsView(self.diagram_scene)
        self.diagram_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.src_item = QDraggablePoint(150,175,"q_source",self._on_diagram_changed)
        self.dst_item = QDraggablePoint(750,175,"q_dest",  self._on_diagram_changed)
        self.diagram_scene.addItem(self.src_item); self.diagram_scene.addItem(self.dst_item)

        self._classical_path_item = QGraphicsPathItem(); self._classical_path_item.setZValue(3)
        self.diagram_scene.addItem(self._classical_path_item)
        self._closest_path_item = QGraphicsPathItem(); self._closest_path_item.setZValue(4)
        self.diagram_scene.addItem(self._closest_path_item)

        self._path_items: list = []
        for i in range(NUM_PATHS):
            p = QClickablePath(i,self); self.diagram_scene.addItem(p); self._path_items.append(p)

        self.phasor_scene = QGraphicsScene(0,0,1000,460)
        self.phasor_view = QGraphicsView(self.phasor_scene)
        self.phasor_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._phasor_bg_rect = self.phasor_scene.addRect(285,28,430,415,QPen(QColor(80,90,120),1),QBrush(_q_color("q_phasor_bg")))
        self._phasor_bg_rect.setZValue(-1)
        cx,cy,r=500,270,PHASOR_RADIUS
        self._phasor_circle = self.phasor_scene.addEllipse(cx-r,cy-r,2*r,2*r,
                                                             QPen(_q_color("q_circle"),1,Qt.PenStyle.DotLine))
        self._phasor_circle.setZValue(5)
        self._resultant_line = QGraphicsLineItem(); self._resultant_line.setZValue(8); self.phasor_scene.addItem(self._resultant_line)
        self._resultant_head = QGraphicsPolygonItem(); self._resultant_head.setPen(QPen(Qt.PenStyle.NoPen))
        self._resultant_head.setZValue(9); self.phasor_scene.addItem(self._resultant_head)
        self._phasor_lines=[]; self._phasor_heads=[]

        pi_lay.addWidget(self.diagram_view,1); pi_lay.addWidget(self.phasor_view,1)
        self.view_stack.addWidget(pi_w)

        # DOUBLE SLIT view (deferred build)
        self._slit_widget = self._build_slit_widget()
        self.view_stack.addWidget(self._slit_widget)

        main.addWidget(self.view_stack,3)

        # ── control panel ─────────────────────────────────────────────────────
        ctrl_w = QWidget(); ctrl_w.setFixedWidth(272)
        ctrl = QVBoxLayout(ctrl_w); ctrl.setContentsMargins(16,16,16,16); ctrl.setSpacing(12)

        eq_grp = QGroupBox("AMPLITUDE"); eq_lay = QVBoxLayout(eq_grp)
        self._eq_label = QLabel(); self._eq_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        eq_lay.addWidget(self._eq_label); ctrl.addWidget(eq_grp)

        # PATH controls
        self._path_ctrl = QWidget(); pc_lay = QVBoxLayout(self._path_ctrl); pc_lay.setContentsMargins(0,0,0,0); pc_lay.setSpacing(10)

        mass_grp = QGroupBox("PARTICLE MASS"); ml = QVBoxLayout(mass_grp)
        self.mass_label = QLabel("m = 1.00"); self.mass_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mass_label.setFont(QFont("Courier New",13,QFont.Weight.Bold)); ml.addWidget(self.mass_label)
        sl_row = QHBoxLayout()
        self.mass_dec = QPushButton("◀"); self.mass_dec.setFixedSize(32,32)
        self.slider = QSlider(Qt.Orientation.Horizontal); self.slider.setRange(5,300); self.slider.setValue(50)
        self.slider.valueChanged.connect(self._on_mass)
        self.mass_inc = QPushButton("▶"); self.mass_inc.setFixedSize(32,32)

        # Hold-to-slide: initial delay 350 ms then repeat every 60 ms
        self._mass_dir = 0
        self._mass_hold_timer  = QTimer(); self._mass_hold_timer.setSingleShot(True)
        self._mass_hold_timer.setInterval(350)
        self._mass_repeat_timer = QTimer(); self._mass_repeat_timer.setInterval(60)
        self._mass_hold_timer.timeout.connect(self._mass_repeat_timer.start)
        self._mass_repeat_timer.timeout.connect(self._mass_repeat_tick)

        self.mass_dec.pressed.connect(lambda: self._mass_press(-1))
        self.mass_dec.released.connect(self._mass_release)
        self.mass_inc.pressed.connect(lambda: self._mass_press(+1))
        self.mass_inc.released.connect(self._mass_release)

        sl_row.addWidget(self.mass_dec); sl_row.addWidget(self.slider,1); sl_row.addWidget(self.mass_inc)
        ml.addLayout(sl_row); pc_lay.addWidget(mass_grp)

        pot_grp = QGroupBox("POTENTIAL"); pot_lay = QVBoxLayout(pot_grp)
        self.pot_combo = QComboBox(); self.pot_combo.addItems(["Free Particle","Linear (Gravity)"])
        self.pot_combo.currentTextChanged.connect(lambda t: self._set_potential("free" if t=="Free Particle" else "linear"))
        pot_lay.addWidget(self.pot_combo); pc_lay.addWidget(pot_grp)

        disp_grp = QGroupBox("DISPLAY"); dl = QVBoxLayout(disp_grp)
        self.classical_btn = QPushButton("Classical Path: ON"); self.classical_btn.clicked.connect(self._toggle_classical)
        dl.addWidget(self.classical_btn); pc_lay.addWidget(disp_grp)

        sel_grp = QGroupBox("PATH SELECTION"); sl2 = QVBoxLayout(sel_grp)
        self.sel_btn = QPushButton("Select Paths: OFF"); self.sel_btn.clicked.connect(self._toggle_sel)
        self.clr_sel_btn = QPushButton("Clear Selection"); self.clr_sel_btn.clicked.connect(self._clear_sel)
        sl2.addWidget(self.sel_btn); sl2.addWidget(self.clr_sel_btn)
        sl2.addWidget(QLabel("Click paths to select.\nEndpoints locked when ON.")); pc_lay.addWidget(sel_grp)

        about_grp = QGroupBox("ABOUT"); al = QVBoxLayout(about_grp)
        al.addWidget(QLabel("Drag endpoints to explore\nhow path geometry affects\nthe quantum amplitude.\n\n●  Green = Source\n●  Red   = Destination\n- - Cyan = Classical path\n\nPhasor chain = e^(iS/ℏ)\nGold arrow = total K."))
        pc_lay.addWidget(about_grp); pc_lay.addStretch()
        ctrl.addWidget(self._path_ctrl)

        # SLIT controls
        self._slit_ctrl = QWidget(); sc_lay = QVBoxLayout(self._slit_ctrl); sc_lay.setContentsMargins(0,0,0,0); sc_lay.setSpacing(10)

        slits_grp = QGroupBox("NUMBER OF SLITS"); sg = QVBoxLayout(slits_grp)
        self.slits_val = QLabel("2"); self.slits_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.slits_val.setFont(QFont("Courier New",26,QFont.Weight.Bold)); sg.addWidget(self.slits_val)
        sb = QHBoxLayout()
        self.slits_dec = QPushButton("−  Remove"); self.slits_dec.clicked.connect(self._dec_slits)
        self.slits_inc = QPushButton("+  Add");    self.slits_inc.clicked.connect(self._inc_slits)
        sb.addWidget(self.slits_dec); sb.addWidget(self.slits_inc); sg.addLayout(sb); sc_lay.addWidget(slits_grp)

        planes_grp = QGroupBox("NUMBER OF PLANES"); pg = QVBoxLayout(planes_grp)
        self.planes_val = QLabel("1"); self.planes_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.planes_val.setFont(QFont("Courier New",26,QFont.Weight.Bold)); pg.addWidget(self.planes_val)
        pb = QHBoxLayout()
        self.planes_dec = QPushButton("−  Remove"); self.planes_dec.clicked.connect(self._dec_planes)
        self.planes_inc = QPushButton("+  Add");    self.planes_inc.clicked.connect(self._inc_planes)
        pb.addWidget(self.planes_dec); pb.addWidget(self.planes_inc); pg.addLayout(pb); sc_lay.addWidget(planes_grp)

        self._slit_info = QGroupBox("ABOUT"); si = QVBoxLayout(self._slit_info)
        self._slit_info_lbl = QLabel(self._slit_info_text())
        self._slit_info_lbl.setWordWrap(True); si.addWidget(self._slit_info_lbl)
        sc_lay.addWidget(self._slit_info)

        # Detector position — ▲/▼ nudge buttons (dot is also draggable on screen)
        det_grp = QGroupBox("DETECTOR POSITION"); dg = QVBoxLayout(det_grp); dg.setSpacing(4)
        self._det_lbl = QLabel("centre")
        self._det_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dg.addWidget(self._det_lbl)
        self._det_up_btn   = QPushButton("▲  Move Up")
        self._det_down_btn = QPushButton("▼  Move Down")
        # Hold-to-move: 300 ms delay then 40 ms repeat
        self._det_dir = 0
        self._det_hold_timer  = QTimer(); self._det_hold_timer.setSingleShot(True); self._det_hold_timer.setInterval(300)
        self._det_repeat_timer = QTimer(); self._det_repeat_timer.setInterval(40)
        self._det_hold_timer.timeout.connect(self._det_repeat_timer.start)
        self._det_repeat_timer.timeout.connect(self._det_repeat_tick)
        self._det_up_btn.pressed.connect(lambda: self._det_press(-1))
        self._det_up_btn.released.connect(self._det_release)
        self._det_down_btn.pressed.connect(lambda: self._det_press(+1))
        self._det_down_btn.released.connect(self._det_release)
        dg.addWidget(self._det_up_btn); dg.addWidget(self._det_down_btn)
        det_hint = QLabel("Or drag the red D dot\ndirectly on the screen.")
        det_hint.setWordWrap(True); dg.addWidget(det_hint)
        sc_lay.addWidget(det_grp)

        # Diffraction toggle
        diff_grp = QGroupBox("DIFFRACTION ENVELOPE"); df = QVBoxLayout(diff_grp)
        self._diff_btn = QPushButton("Diffraction: OFF")
        self._diff_btn.clicked.connect(self._toggle_diffraction)
        df.addWidget(self._diff_btn)
        diff_hint2 = QLabel("ON = sinc envelope per slit\nOFF = equal amplitude")
        diff_hint2.setWordWrap(True); df.addWidget(diff_hint2)
        sc_lay.addWidget(diff_grp)

        sc_lay.addStretch()
        self._slit_ctrl.setVisible(False); ctrl.addWidget(self._slit_ctrl)

        ctrl.addStretch()
        main.addWidget(ctrl_w)
        root.addLayout(main)
        self._initialized = False  # will be set True after __init__ finishes

    def _build_slit_widget(self):
        import itertools

        SCENE_W=1000; SCENE_H=350; MARGIN_Y=30; SOURCE_X=60; SCREEN_X=920; INTENSITY_W=55
        K_WAVE=0.51; SLIT_SEP=80; SLIT_WIDTH_FRACTION=1/3; PLANE_SEP=110

        w = QWidget(); lay = QVBoxLayout(w); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)

        # diagram — use a subclassed view so the detector dot is draggable
        self._slit_diag_scene = QGraphicsScene(0,0,SCENE_W,SCENE_H)

        parent_self = self   # capture for inner class
        class _SlitView(QGraphicsView):
            def __init__(self, scene):
                super().__init__(scene)
                self.setRenderHint(QPainter.RenderHint.Antialiasing)
                self._dragging_det = False
            def mousePressEvent(self, ev):
                sp = self.mapToScene(ev.pos())
                screen_x = parent_self._SC_SCRX - parent_self._SC_IW - 4
                det_y    = parent_self._detector_y
                # Hit-test: within 14 px of detector dot
                if abs(sp.x() - screen_x) < 18 and abs(sp.y() - det_y) < 14:
                    self._dragging_det = True; ev.accept(); return
                super().mousePressEvent(ev)
            def mouseMoveEvent(self, ev):
                if self._dragging_det:
                    sp = self.mapToScene(ev.pos())
                    parent_self._on_detector_moved(sp.y()); ev.accept(); return
                super().mouseMoveEvent(ev)
            def mouseReleaseEvent(self, ev):
                if self._dragging_det:
                    self._dragging_det = False; ev.accept(); return
                super().mouseReleaseEvent(ev)

        self._slit_diag_view = _SlitView(self._slit_diag_scene)
        self._slit_diag_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._slit_diag_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._slit_diag_view.fitInView(self._slit_diag_scene.sceneRect(),
                                        Qt.AspectRatioMode.IgnoreAspectRatio)

        # phasor — wide scene so large chains have room
        self._slit_phasor_scene = QGraphicsScene(0,0,1000,460)
        self._slit_phasor_view  = QGraphicsView(self._slit_phasor_scene)
        self._slit_phasor_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Background fills the usable area; reference circle radius matches PHASOR_DISPLAY_R
        PDISP = 180   # must match PHASOR_DISPLAY_R in _rebuild_slit_phasors
        spbg = self._slit_phasor_scene.addRect(0, 0, 1000, 460,
            QPen(Qt.PenStyle.NoPen), QBrush(_q_color("q_phasor_bg")))
        spbg.setZValue(-1); self._sp_bg_rect = spbg
        cx, cy_p, r = 500, 230, PDISP
        # Outer reference circle = total chain length (always visible)
        self._sp_circle = self._slit_phasor_scene.addEllipse(
            cx-r, cy_p-r, 2*r, 2*r, QPen(_q_color("q_circle"), 1, Qt.PenStyle.DotLine))
        self._sp_circle.setZValue(5)
        # Inner unit circle (small, just for reference)
        self._sp_unit_circle = self._slit_phasor_scene.addEllipse(
            cx-20, cy_p-20, 40, 40, QPen(_q_color("q_circle"), 1, Qt.PenStyle.DotLine))
        self._sp_unit_circle.setZValue(5)
        self._sp_res_line = QGraphicsLineItem(); self._sp_res_line.setZValue(8)
        self._slit_phasor_scene.addItem(self._sp_res_line)
        self._sp_res_head = QGraphicsPolygonItem(); self._sp_res_head.setPen(QPen(Qt.PenStyle.NoPen))
        self._sp_res_head.setZValue(9); self._slit_phasor_scene.addItem(self._sp_res_head)
        self._sp_phasor_lines=[]; self._sp_phasor_heads=[]; self._sp_info_lbl=None

        lay.addWidget(self._slit_diag_view,1); lay.addWidget(self._slit_phasor_view,1)

        # store constants on self for use in refresh
        self._SC_W=SCENE_W; self._SC_H=SCENE_H; self._SC_MY=MARGIN_Y
        self._SC_SX=SOURCE_X; self._SC_SCRX=SCREEN_X; self._SC_IW=INTENSITY_W
        self._SC_KW=K_WAVE; self._SC_SS=SLIT_SEP; self._SC_SWF=SLIT_WIDTH_FRACTION
        self._SC_PS=PLANE_SEP

        self._slit_static_items=[]; self._slit_path_items=[]; self._slit_intensity_items=[]
        # Initialise detector to centre of scene
        self._detector_y = self._SC_H / 2
        return w

    def _slit_plane_xs(self):
        n = self._num_planes
        screen_x = self._SC_SCRX - self._SC_IW - 4
        avail_x = screen_x - self._SC_SX - 100
        sep = min(self._SC_PS, avail_x / max(n + 1, 2))
        centre = (self._SC_SX + 80 + screen_x) / 2
        total = (n - 1) * sep
        start = centre - total / 2
        return [start + i * sep for i in range(n)]

    def _slit_ys(self):
        n   = self._num_slits
        cy  = self._SC_H / 2
        # Usable vertical band — keep slits well inside scene margins
        usable = self._SC_H - 2 * self._SC_MY - 30   # 15 px guard each side
        if n == 1:
            return [cy]
        # Maximum allowed slit separation so all N slits fit
        max_sep = usable / (n - 1)
        # Target: keep visual separation comfortable but bounded
        sep = min(self._SC_SS * 0.85, max_sep)

        # ── Key fix: always include cy (the classical/min-action path) ────────
        # For ODD n: the middle slit naturally falls on cy — done.
        # For EVEN n: a naive symmetric layout puts slits at ±sep/2, ±3sep/2…
        #   none at cy, so the straight path hits a wall.
        # Fix for even: shift the whole array by -sep/2 so the lowest of the
        # upper half sits at cy, giving a slit exactly on cy.
        # More robustly: always build the array centred on cy with one forced
        # slit there by using an odd-count layout and inserting cy if needed.
        # Compute separation bounded so all slits fit within the usable band
        top_limit = self._SC_MY + 15
        bot_limit = self._SC_H - self._SC_MY - 15
        usable    = bot_limit - top_limit
        max_sep   = usable / (n - 1)
        sep       = min(self._SC_SS * 0.85, max_sep)

        # Symmetric array centred on cy — for even N there is naturally no slit
        # at cy, so the barrier runs through the centre (physically correct).
        positions = [cy + (i - (n - 1) / 2) * sep for i in range(n)]
        return positions

    def _rebuild_slit(self):
        import itertools
        for item in self._slit_static_items + self._slit_path_items + self._slit_intensity_items:
            self._slit_diag_scene.removeItem(item)
        self._slit_static_items.clear(); self._slit_path_items.clear(); self._slit_intensity_items.clear()

        cy       = self._SC_H / 2
        det_y    = getattr(self, '_detector_y', cy)   # movable detector y in scene coords
        src      = QPointF(self._SC_SX, cy)
        screen_x = self._SC_SCRX - self._SC_IW - 4
        N_slits  = self._num_slits
        N_planes = self._num_planes
        use_diff = getattr(self, '_diffraction_on', False)

        d      = self._SC_SS
        slit_w = d * N_slits / (N_slits + 2.0)
        plane_xs = self._slit_plane_xs()
        slit_ys  = self._slit_ys()
        k   = self._SC_KW
        lam = 2 * math.pi / k

        # Actual slit separation from the (now corrected) layout
        actual_sep = (slit_ys[-1] - slit_ys[0]) / max(N_slits - 1, 1) if N_slits > 1 else d
        # Slit half-width: never more than 45% of actual separation so gaps stay visible
        slit_half  = min(slit_w / 2, actual_sep * 0.45)
        # Wall fill fraction for alpha/thickness
        fill_frac  = min(slit_half * 2 / max(actual_sep, 1), 0.95)

        # ── Source dot ────────────────────────────────────────────────────────
        def add_s(item): self._slit_static_items.append(item); return item
        r = 9
        add_s(self._slit_diag_scene.addEllipse(src.x()-r, src.y()-r, 2*r, 2*r,
            QPen(_q_color("q_dot_outline"), 2), QBrush(_q_color("q_source")))).setZValue(20)
        sl = self._slit_diag_scene.addText("S", QFont("Courier New", 8, QFont.Weight.Bold))
        sl.setDefaultTextColor(_q_color("q_source")); sl.setPos(src.x()-4, src.y()-22); sl.setZValue(21); add_s(sl)

        # ── Walls ─────────────────────────────────────────────────────────────
        wall_alpha = int(max(20, 200 * (1 - fill_frac)))
        wall_col   = QColor(_q_color("q_slit_wall")); wall_col.setAlpha(wall_alpha)
        wall_pen   = QPen(wall_col, 0); wall_brush = QBrush(wall_col)

        top_bound = self._SC_MY
        bot_bound = self._SC_H - self._SC_MY

        for px in plane_xs:
            gaps  = [(max(top_bound, sy - slit_half), min(bot_bound, sy + slit_half))
                     for sy in slit_ys]
            # Wall sections between / above / below slits — clamped to scene
            secs = []
            secs.append((top_bound, gaps[0][0]))
            for j in range(len(gaps) - 1):
                secs.append((gaps[j][1], gaps[j+1][0]))
            secs.append((gaps[-1][1], bot_bound))
            wall_w = max(3, int(8 * (1 - fill_frac)) + 2)
            for wy1, wy2 in secs:
                h = wy2 - wy1
                if h > 1.0:
                    add_s(self._slit_diag_scene.addRect(
                        px - wall_w/2, wy1, wall_w, h, wall_pen, wall_brush)).setZValue(5)

        # ── Screen ────────────────────────────────────────────────────────────
        scr = add_s(self._slit_diag_scene.addRect(screen_x, self._SC_MY, 4,
            self._SC_H - 2*self._SC_MY, QPen(_q_color("q_slit_screen"), 2),
            QBrush(_q_color("q_slit_screen")))); scr.setZValue(5)
        sl2 = self._slit_diag_scene.addText("Screen", QFont("Courier New", 7))
        sl2.setDefaultTextColor(_q_color("q_slit_screen"))
        sl2.setPos(screen_x-18, self._SC_MY-18); sl2.setZValue(6); add_s(sl2)
        for pi, px in enumerate(plane_xs):
            t = self._slit_diag_scene.addText(
                f"P{pi+1}" if N_planes > 1 else "Plane", QFont("Courier New", 7))
            t.setDefaultTextColor(_q_color("q_slit_screen"))
            t.setPos(px-8, self._SC_MY-18); t.setZValue(6); add_s(t)

        # ── Movable detector dot on screen ────────────────────────────────────
        dst_dot = self._slit_diag_scene.addEllipse(screen_x-2, det_y-8, 8, 16,
            QPen(_q_color("q_dot_outline"), 1), QBrush(_q_color("q_dest")))
        dst_dot.setZValue(20); add_s(dst_dot)
        dl = self._slit_diag_scene.addText("D", QFont("Courier New", 8, QFont.Weight.Bold))
        dl.setDefaultTextColor(_q_color("q_dest")); dl.setPos(screen_x+8, det_y-14); dl.setZValue(21); add_s(dl)

        # ── Amplitude at each screen point ────────────────────────────────────
        # For each slit si at plane pi the contribution to screen point sy is:
        #   amplitude = sinc(β_in)·sinc(β_out)   [if diffraction ON]
        #             = 1                          [if diffraction OFF]
        #   phase     = k · (L_in + L_out)
        # We sum over all (slit, plane) combos: one combo = one specific path.

        combos = list(itertools.product(range(N_slits), repeat=N_planes))
        n_combos = len(combos)

        # ── Vectorised intensity on screen (NumPy complex64) ──────────────────
        # Replaces O(n_combos × N_planes × num_pts) Python loop with NumPy ops.
        # For 8×4 = 4096 combos: ~70ms vs ~30 seconds in pure Python.
        num_pts   = 120
        sc_ys_arr = np.linspace(self._SC_MY, self._SC_H - self._SC_MY, num_pts)
        screen_ys = sc_ys_arr.tolist()

        combos_arr  = np.array(combos, dtype=np.int32)         # (C, P)
        slit_ys_arr = np.array(slit_ys, dtype=np.float32)      # (N_slits,)
        plane_xs_arr= np.array(plane_xs, dtype=np.float32)     # (P,)
        sc_ys_f     = sc_ys_arr.astype(np.float32)             # (S,)

        slit_y_used = slit_ys_arr[combos_arr]                  # (C, P)
        src_x_f = np.float32(src.x()); src_y_f = np.float32(cy)

        # Incoming distances: prev element → each slit (C, P)
        prev_xs       = np.empty(N_planes, dtype=np.float32)
        prev_xs[0]    = src_x_f
        if N_planes > 1: prev_xs[1:] = plane_xs_arr[:-1]
        prev_ys       = np.empty((n_combos, N_planes), dtype=np.float32)
        prev_ys[:, 0] = src_y_f
        if N_planes > 1: prev_ys[:, 1:] = slit_y_used[:, :-1]

        dx_in   = (plane_xs_arr[np.newaxis, :] - prev_xs[np.newaxis, :])  # (1, P)
        dy_in   = slit_y_used - prev_ys                                     # (C, P)
        dist_in = np.sqrt(dx_in**2 + dy_in**2)                             # (C, P)

        if use_diff:
            sin_in  = np.where(dist_in > 0, dy_in / np.maximum(dist_in, 1e-9), 0.0)
            beta_in = np.float32(math.pi * slit_w / lam) * sin_in
            sinc_in = np.where(np.abs(beta_in) < 1e-9, np.float32(1.0),
                                np.sin(beta_in) / np.where(np.abs(beta_in) < 1e-9, np.float32(1.0), beta_in))
        else:
            sinc_in = np.ones((n_combos, N_planes), dtype=np.float32)

        # Build cumulative screen-independent complex amplitude A (C,)
        kf = np.float32(k)
        A  = (sinc_in[:, 0] * np.exp(1j * kf * dist_in[:, 0])).astype(np.complex64)

        for p in range(1, N_planes):
            # Segment: slit at plane p-1 → slit at plane p (not source→slit)
            dx_m   = plane_xs_arr[p] - plane_xs_arr[p-1]
            dy_m   = slit_y_used[:, p] - slit_y_used[:, p-1]
            d_mid  = np.sqrt(dx_m**2 + dy_m**2, dtype=np.float32)
            if use_diff:
                sin_m   = np.where(d_mid > 0, dy_m / np.maximum(d_mid, 1e-9), 0.0)
                beta_m  = np.float32(math.pi * slit_w / lam) * sin_m
                sinc_m  = np.where(np.abs(beta_m) < 1e-9, np.float32(1.0),
                                    np.sin(beta_m) / np.where(np.abs(beta_m) < 1e-9, np.float32(1.0), beta_m))
            else:
                sinc_m = np.float32(1.0)
            A *= (sinc_m * np.exp(1j * kf * d_mid)).astype(np.complex64)
            A *= (sinc_in[:, p] * np.exp(1j * kf * dist_in[:, p])).astype(np.complex64)

        # Outgoing: last-plane slit → each screen_y  (C, S)
        last_sl_ys = slit_y_used[:, -1]           # (C,)
        dx_out     = np.float32(screen_x - plane_xs_arr[-1])
        dy_out     = (sc_ys_f[np.newaxis, :] - last_sl_ys[:, np.newaxis])  # (C, S)
        dist_out_l = np.sqrt(dx_out**2 + dy_out**2, dtype=np.float32)      # (C, S)

        if use_diff:
            sin_out  = dy_out / np.maximum(dist_out_l, 1e-9)
            beta_out = np.float32(math.pi * slit_w / lam) * sin_out
            sinc_out = np.where(np.abs(beta_out) < 1e-9, np.float32(1.0),
                                 np.sin(beta_out) / np.where(np.abs(beta_out) < 1e-9, np.float32(1.0), beta_out))
        else:
            sinc_out = np.float32(1.0)

        # K(s) = Σ_c  A[c] · sinc_out[c,s] · exp(i·k·dist_out[c,s])
        out_phasors = (sinc_out * np.exp(1j * kf * dist_out_l)).astype(np.complex64)  # (C, S)
        # Use BLAS-level matrix multiply: (1,C) @ (C,S) → (1,S) — ~100x faster than
        # elementwise broadcast + sum for large C (e.g. 4096 combos)
        K_s = (A[np.newaxis, :] @ out_phasors)[0]             # (S,)
        intensities_arr = (K_s.real**2 + K_s.imag**2).astype(np.float64)
        max_I = float(intensities_arr.max()) if intensities_arr.max() > 0 else 1.0
        intensities = intensities_arr.tolist()

        # ── Classical-path marker at cy ────────────────────────────────────────
        mk_col = QColor(_q_color("q_classical")); mk_col.setAlpha(180)
        mk = self._slit_diag_scene.addLine(screen_x-14, cy, screen_x+self._SC_IW+4, cy,
            QPen(mk_col, 2, Qt.PenStyle.DashLine)); mk.setZValue(8)
        self._slit_intensity_items.append(mk)
        mk_lbl = self._slit_diag_scene.addText("classical path", QFont("Courier New", 6))
        mk_lbl.setDefaultTextColor(_q_color("q_classical"))
        mk_lbl.setPos(screen_x-72, cy-12); mk_lbl.setZValue(9)
        self._slit_intensity_items.append(mk_lbl)

        # ── Intensity image — fully vectorised, zero Python loops ─────────────
        bg_bar = self._slit_diag_scene.addRect(screen_x+4, self._SC_MY, self._SC_IW,
            self._SC_H - 2*self._SC_MY, QPen(Qt.PenStyle.NoPen),
            QBrush(_q_color("q_phasor_bg"))); bg_bar.setZValue(3)
        self._slit_intensity_items.append(bg_bar)

        img_h = int(self._SC_H - 2*self._SC_MY)
        img_w = int(self._SC_IW - 2)
        ic = _q_color("q_intensity")
        ir, ig, ib_v = ic.red(), ic.green(), ic.blue()
        # Upsample 120 intensity samples to img_h pixel rows
        norms_img = np.interp(np.linspace(0, 1, img_h),
                              np.linspace(0, 1, num_pts),
                              intensities_arr / max_I).astype(np.float32)   # (H,)
        widths = np.clip((norms_img * img_w).astype(np.int32), 1, img_w)   # (H,)
        alphas = np.clip((55 + norms_img * 200), 0, 255).astype(np.uint32) # (H,)
        col32  = (alphas << 24) | (ir << 16) | (ig << 8) | int(ib_v)       # (H,)
        # Vectorised mask: col_idx[col] < widths[row] — no Python loop
        col_idx = np.arange(img_w, dtype=np.int32)[np.newaxis, :]          # (1, W)
        mask    = col_idx < widths[:, np.newaxis]                           # (H, W)
        buf     = np.where(mask, col32[:, np.newaxis], np.uint32(0)).astype(np.uint32)
        img     = QImage(buf.tobytes(), img_w, img_h, img_w*4,
                         QImage.Format.Format_ARGB32).copy()
        pix_item = self._slit_diag_scene.addPixmap(QPixmap.fromImage(img))
        pix_item.setPos(screen_x+4, self._SC_MY); pix_item.setZValue(4)
        self._slit_intensity_items.append(pix_item)

        # ── All paths drawn to the detector point ─────────────────────────────
        # Strategy: always draw every unique (plane, slit) pair at least once,
        # using round-robin fills for other planes so no slit is over-represented.
        n_combos = len(combos)
        if n_combos <= 60:
            draw_combos = combos
        else:
            seen = set()
            draw_combos = []
            # Round 1: for each plane pi and each slit si, create a combo where
            # plane pi uses slit si and ALL OTHER planes cycle through slits evenly
            # (modulo N_slits) — this prevents the "everything else = slit 0" bias.
            for pi in range(N_planes):
                for si in range(N_slits):
                    c = tuple(
                        si if p == pi else (si + p + 1) % N_slits
                        for p in range(N_planes)
                    )
                    if c not in seen:
                        seen.add(c); draw_combos.append(c)
            # Round 2: fill remaining budget with evenly-strided sample
            remaining = [c for c in combos if c not in seen]
            budget = max(0, 80 - len(draw_combos))
            step = max(1, len(remaining) // max(1, budget))
            for c in remaining[::step]:
                if c not in seen:
                    seen.add(c); draw_combos.append(c)

        path_alpha  = max(15, 120 - N_slits * 10 - N_planes * 8)
        for ci, combo in enumerate(draw_combos):
            hue = int(ci / max(len(draw_combos), 1) * 280)
            col = QColor(); col.setHsv(hue, 155, 205, path_alpha)
            wps = [(src.x(), cy)]
            for pi, si in enumerate(combo):
                wps.append((plane_xs[pi], slit_ys[si]))
            wps.append((screen_x, det_y))   # ← detector, not cy
            pp = QPainterPath(); pp.moveTo(wps[0][0], wps[0][1])
            for px2, py2 in wps[1:]: pp.lineTo(px2, py2)
            item = self._slit_diag_scene.addPath(pp, QPen(col, 1.2)); item.setZValue(3)
            self._slit_path_items.append(item)

        # ── Classical straight path ────────────────────────────────────────────
        cl_col = QColor(_q_color("q_classical")); cl_col.setAlpha(200)
        cl_path = QPainterPath()
        cl_path.moveTo(src.x(), cy); cl_path.lineTo(screen_x, cy)
        cl_item = self._slit_diag_scene.addPath(cl_path, QPen(cl_col, 2.5))
        cl_item.setZValue(6); self._slit_path_items.append(cl_item)

        # ── Annotation ────────────────────────────────────────────────────────
        prog = min((N_slits-1)/7.0 * (N_planes/4.0), 1.0)
        diff_txt = "sinc×e^(ikL)" if use_diff else "e^(ikL) only"
        note_txt = (f"N={N_slits} slits  ×  {N_planes} plane(s)  →  {n_combos} paths  |  {diff_txt}\n"
                    f"classical limit: {int(prog*100)}%  {'▓'*int(prog*10)}{'░'*(10-int(prog*10))}")
        note = self._slit_diag_scene.addText(note_txt, QFont("Courier New", 7))
        note.setDefaultTextColor(_q_color("q_phasor"))
        note.setPos(self._SC_SX, self._SC_H - self._SC_MY + 2); note.setZValue(9)
        self._slit_static_items.append(note)

        # ── Phasors at detector point — use draw_combos so scale stays visible ──
        self._rebuild_slit_phasors(draw_combos, slit_ys, plane_xs, screen_x, det_y, slit_w, k, lam, n_combos)

        # Ensure view always fits the full scene regardless of widget size
        self._slit_diag_view.fitInView(
            QRectF(0, 0, self._SC_W, self._SC_H),
            Qt.AspectRatioMode.KeepAspectRatio)

    def _rebuild_slit_phasors(self, combos, slit_ys, plane_xs, screen_x, sy, slit_w, k, lam, total_combos=None):
        """Phasor chain at the centre-screen point using sinc×interference amplitude."""
        for item in self._sp_phasor_lines + self._sp_phasor_heads:
            self._slit_phasor_scene.removeItem(item)
        self._sp_phasor_lines.clear(); self._sp_phasor_heads.clear()
        if self._sp_info_lbl:
            self._slit_phasor_scene.removeItem(self._sp_info_lbl); self._sp_info_lbl = None

        src_x = self._SC_SX
        cy_src = self._SC_H / 2   # source y is always scene centre

        phasor_data = []
        for combo in combos:
            # Each path contributes e^(iS/hbar) — a unit-amplitude phasor.
            # The amplitude is ALWAYS 1; only the phase (total path length × k)
            # varies between paths. Sinc/diffraction weighting affects intensity
            # but NOT the per-path amplitude in the Feynman sense.
            total_L = 0.0
            prev_x, prev_y = src_x, cy_src
            for pi, si in enumerate(combo):
                px = plane_xs[pi]; sy_sl = slit_ys[si]
                total_L += math.hypot(px - prev_x, sy_sl - prev_y)
                prev_x, prev_y = px, sy_sl
            # Final leg: last slit → detector
            total_L += math.hypot(screen_x - prev_x, sy - prev_y)
            ph = k * total_L
            phasor_data.append((math.cos(ph), math.sin(ph)))

        N = max(len(phasor_data), 1)
        # All phasors have amplitude exactly 1 (they are e^{iS/hbar}).
        # Scale so the full chain length N × 1 fits in PHASOR_DISPLAY_R.
        PHASOR_DISPLAY_R = 180.0
        scale = PHASOR_DISPLAY_R / N
        MIN_ARROW_PX = 2.0
        cx_p = 500.0; cy_p = 230.0; tip_x, tip_y = cx_p, cy_p

        for i, (re, im) in enumerate(phasor_data):
            hue = int(i / N * 280); col = QColor(); col.setHsv(hue, 200, 220)
            pdx = scale * re; pdy = scale * im
            nx, ny = tip_x + pdx, tip_y + pdy
            # Thinner lines for large N so the chain doesn't become a solid blob
            lw = max(0.5, 1.8 - N * 0.015)
            seg = QGraphicsLineItem(tip_x, tip_y, nx, ny)
            seg.setPen(QPen(col, lw)); seg.setZValue(6)
            self._slit_phasor_scene.addItem(seg); self._sp_phasor_lines.append(seg)
            sl = math.hypot(pdx, pdy)
            if sl > MIN_ARROW_PX:
                head_sz = max(3.0, min(sl * 0.35, 8.0))
                head = QGraphicsPolygonItem(_arrowhead(tip_x, tip_y, nx, ny, head_sz))
                head.setBrush(QBrush(col)); head.setPen(QPen(Qt.PenStyle.NoPen))
                head.setZValue(7); self._slit_phasor_scene.addItem(head)
                self._sp_phasor_heads.append(head)
            tip_x, tip_y = nx, ny

        res_col = _q_color("q_resultant")
        # Resultant: from origin to final tip — always drawn thick and visible
        res_len = math.hypot(tip_x - cx_p, tip_y - cy_p)
        self._sp_res_line.setLine(cx_p, cy_p, tip_x, tip_y)
        self._sp_res_line.setPen(QPen(res_col, max(2.5, min(5.0, res_len * 0.04))))
        self._sp_res_head.setPolygon(_arrowhead(cx_p, cy_p, tip_x, tip_y, max(10, min(18, res_len * 0.12))))
        self._sp_res_head.setBrush(QBrush(res_col))

        prog = min((self._num_slits-1)/7.0 * (self._num_planes/4.0), 1.0)
        resultant_mag = math.hypot(tip_x - cx_p, tip_y - cy_p) / PHASOR_DISPLAY_R
        tot_str = f"/{total_combos}" if total_combos and total_combos != N else ""
        info = (f"Showing {N}{tot_str} phasors  |  each arrow = e^(ikL), unit amplitude\n"
                f"Gold = resultant (|K|/N={resultant_mag:.3f})  |  classical limit: {int(prog*100)}%")
        lbl = self._slit_phasor_scene.addText(info, QFont("Courier New", 9))
        lbl.setDefaultTextColor(_q_color("q_phasor"))
        lbl.setPos(10, 420); lbl.setZValue(10)
        self._sp_info_lbl = lbl

    def _on_diagram_changed(self):
        if getattr(self,"_initialized",False): self._update_paths()

    def _set_mode(self,m):
        self._mode=m
        self.view_stack.setCurrentIndex(0 if m=="path" else 1)
        self._path_ctrl.setVisible(m=="path"); self._slit_ctrl.setVisible(m=="slit")
        if m=="slit": self._rebuild_slit()
        self._apply_styles()

    def _midpoints(self):
        src=self.src_item.scenePos(); dst=self.dst_item.scenePos()
        dx=dst.x()-src.x(); dy=dst.y()-src.y(); L=math.hypot(dx,dy)
        if L<1e-8: return []
        px,py=-dy/L,dx/L; mx=(src.x()+dst.x())/2; my=(src.y()+dst.y())/2
        return [QPointF(mx+px*(i-NUM_PATHS//2)/(NUM_PATHS//2)*PATH_SPREAD,
                        my+py*(i-NUM_PATHS//2)/(NUM_PATHS//2)*PATH_SPREAD)
                for i in range(NUM_PATHS)]

    def _classical_pts(self,src,dst,n=120):
        pts=[]
        if self._potential=="free":
            for k in range(n+1):
                s=k/n; pts.append(QPointF(src.x()+s*(dst.x()-src.x()),src.y()+s*(dst.y()-src.y())))
        else:
            x0,y0=src.x(),src.y(); xf,yf=dst.x(),dst.y()
            a_scr=GRAVITY_A*PIXELS_PER_UNIT; v0y=(yf-y0)/T-0.5*a_scr*T
            for k in range(n+1):
                t=k/n*T; pts.append(QPointF(x0+(xf-x0)*t/T,y0+v0y*t+0.5*a_scr*t**2))
        return pts

    def _update_paths(self):
        if not getattr(self,"_initialized",False): return
        src=self.src_item.scenePos(); dst=self.dst_item.scenePos()
        mids=self._midpoints()
        if not mids: return
        N=NUM_PATHS; phases=[]; actions=[]
        for i,mid in enumerate(mids):
            p=QPainterPath(); p.moveTo(src); p.lineTo(mid); p.lineTo(dst)
            self._path_items[i].setPath(p)
            S=_compute_action_q(src,mid,dst,self._mass,self._potential)
            ph=S/hbar; phases.append(ph); actions.append(S)

        norm_ph=[_normalize_phase(ph) for ph in phases]
        cl_pts=self._classical_pts(src,dst)
        cp=QPainterPath()
        if cl_pts: cp.moveTo(cl_pts[0]); [cp.lineTo(pt) for pt in cl_pts[1:]]
        self._classical_path_item.setPath(cp)
        self._classical_path_item.setPen(QPen(_q_color("q_classical"),2,Qt.PenStyle.DashLine))

        if self._show_classical and cl_pts:
            cl_arr  = np.array([(p.x(), p.y()) for p in cl_pts], dtype=np.float32)  # (120, 2)
            mid_arr = np.array([(m.x(), m.y()) for m in mids], dtype=np.float32)     # (41, 2)
            # Euclidean distance: (41, 1, 2) - (1, 120, 2) → min over axis=1
            diffs = mid_arr[:, np.newaxis, :] - cl_arr[np.newaxis, :, :]             # (41,120,2)
            ci2   = int(np.argmin(np.sqrt((diffs**2).sum(axis=2)).min(axis=1)))
            qp=QPainterPath(); qp.moveTo(src); qp.lineTo(mids[ci2]); qp.lineTo(dst)
            self._closest_path_item.setPath(qp)
            self._closest_path_item.setPen(QPen(_q_color("q_closest"),6))
        else:
            self._closest_path_item.setPath(QPainterPath())

        for item in self._phasor_lines+self._phasor_heads:
            self.phasor_scene.removeItem(item)
        self._phasor_lines.clear(); self._phasor_heads.clear()

        for idx in sorted(self._selected_path_indices):
            if idx not in self._path_colors:
                self._path_colors[idx] = _path_hue(self._next_color_rank)
                self._next_color_rank += 1

        # Pre-create shared pen objects — avoids allocating QPen/QColor per arrow
        _dim_pen  = QPen(_q_color("q_phasor"), 1.5)
        _dim_brush= QBrush(_q_color("q_phasor"))
        _no_pen   = QPen(Qt.PenStyle.NoPen)

        scale=PHASOR_RADIUS/math.sqrt(N); tip_x=500.0; tip_y=270.0
        for i,phase in enumerate(norm_ph):
            is_sel=i in self._selected_path_indices
            col=self._path_colors[i] if is_sel else None
            pw=3.0 if is_sel else 1.5
            if is_sel:
                self._path_items[i].setPen(QPen(col, pw))
            else:
                self._path_items[i].setPen(_dim_pen)
            pdx=scale*math.cos(phase); pdy=scale*math.sin(phase)
            nx,ny=tip_x+pdx,tip_y+pdy
            seg=QGraphicsLineItem(tip_x,tip_y,nx,ny)
            if is_sel:
                seg.setPen(QPen(col, 2.0))
            else:
                seg.setPen(_dim_pen)
            seg.setZValue(6)
            self.phasor_scene.addItem(seg); self._phasor_lines.append(seg)
            sl=math.hypot(pdx,pdy)
            if sl>1.0:
                sz=max(10.0,sl*0.55) if is_sel else max(7.0,sl*0.45)
                poly=_arrowhead(tip_x,tip_y,nx,ny,sz)
                head=QGraphicsPolygonItem(poly)
                if is_sel:
                    head.setBrush(QBrush(col)); head.setPen(_no_pen)
                else:
                    head.setBrush(_dim_brush); head.setPen(_no_pen)
                head.setZValue(8 if is_sel else 7)
                self.phasor_scene.addItem(head); self._phasor_heads.append(head)
            tip_x,tip_y=nx,ny

        res_col=_q_color("q_resultant"); cx2,cy2=500.0,270.0
        self._resultant_line.setLine(cx2,cy2,tip_x,tip_y); self._resultant_line.setPen(QPen(res_col,3))
        self._resultant_head.setPolygon(_arrowhead(cx2,cy2,tip_x,tip_y,13)); self._resultant_head.setBrush(QBrush(res_col))

    def _on_mass(self,val):
        self._mass=val/50.0; self.mass_label.setText(f"m = {self._mass:.2f}"); self._update_paths()
    def _step_mass(self,d): self.slider.setValue(max(5,min(300,self.slider.value()+d)))
    def _mass_press(self, direction: int):
        self._mass_dir = direction
        self._step_mass(direction * 3)          # immediate single step on click
        self._mass_hold_timer.start()           # start delay before repeat
    def _mass_release(self):
        self._mass_hold_timer.stop()
        self._mass_repeat_timer.stop()
        self._mass_dir = 0
    def _mass_repeat_tick(self):
        self._step_mass(self._mass_dir * 2)     # smooth small steps while held
    def _set_potential(self,p): self._potential=p; self._update_paths()
    def _toggle_classical(self):
        self._show_classical=not self._show_classical
        self.classical_btn.setText("Classical Path: ON" if self._show_classical else "Classical Path: OFF")
        self._update_paths()
    def _toggle_sel(self):
        self._path_sel_enabled=not self._path_sel_enabled
        active=self._path_sel_enabled
        self.src_item.set_movable(not active); self.dst_item.set_movable(not active)
        self.sel_btn.setText("Select Paths: ON" if active else "Select Paths: OFF")
        self._apply_styles()
    def _clear_sel(self):
        self._selected_path_indices.clear(); self._path_colors.clear()
        self._color_rank.clear(); self._next_color_rank = 0
        self._update_paths()

    def _on_detector_moved(self, new_y_scene: float):
        """Move detector to new_y_scene (scene coords), clamp, update label, rebuild."""
        lo = self._SC_MY; hi = self._SC_H - self._SC_MY
        self._detector_y = max(lo, min(hi, new_y_scene))
        offset_px = self._detector_y - self._SC_H / 2
        self._det_lbl.setText(f"y={offset_px:+.0f}px")
        self._slit_rebuild_timer.start()

    def _det_press(self, direction: int):
        self._det_dir = direction
        self._nudge_detector()
        self._det_hold_timer.start()

    def _det_release(self):
        self._det_hold_timer.stop(); self._det_repeat_timer.stop(); self._det_dir = 0

    def _det_repeat_tick(self):
        self._nudge_detector()

    def _nudge_detector(self):
        step = 4 * self._det_dir   # 4 px per tick
        self._on_detector_moved(self._detector_y + step)

    def _toggle_diffraction(self):
        self._diffraction_on = not self._diffraction_on
        self._diff_btn.setText("Diffraction: ON" if self._diffraction_on else "Diffraction: OFF")
        self._slit_rebuild_timer.start()

    def _inc_slits(self):
        self._num_slits=min(8,self._num_slits+1); self.slits_val.setText(str(self._num_slits))
        self._slit_rebuild_timer.start(); self._slit_info_lbl.setText(self._slit_info_text())
    def _dec_slits(self):
        self._num_slits=max(1,self._num_slits-1); self.slits_val.setText(str(self._num_slits))
        self._slit_rebuild_timer.start(); self._slit_info_lbl.setText(self._slit_info_text())
    def _inc_planes(self):
        self._num_planes=min(4,self._num_planes+1); self.planes_val.setText(str(self._num_planes))
        self._slit_rebuild_timer.start(); self._slit_info_lbl.setText(self._slit_info_text())
    def _dec_planes(self):
        self._num_planes=max(1,self._num_planes-1); self.planes_val.setText(str(self._num_planes))
        self._slit_rebuild_timer.start(); self._slit_info_lbl.setText(self._slit_info_text())

    def _slit_info_text(self):
        n=self._num_slits**self._num_planes
        prog=min((self._num_slits-1)/7.0*(self._num_planes/4.0),1.0)
        return (f"Slits:   {self._num_slits}  per plane\nPlanes:  {self._num_planes}\nPaths:   {n}  total\n\n"
                f"Classical limit: {int(prog*100)}%\n"
                f"{'▓'*int(prog*10)}{'░'*(10-int(prog*10))}\n\n"
                "More slits = more of space\nsampled = walls disappear.\nMore planes = more screens.\n\n"
                "Feynman: infinite slits &\nplanes → integral over ALL\npaths → stationary phase\n→ classical straight line.\n\n"
                "Watch the intensity peak\nsharpen toward centre as\nyou add slits & planes.")

    def _apply_styles(self):
        bg=C["bg"]; pan=C["panel"]; brd=C["border"]
        self.setStyleSheet(f"background:{bg};")

        q_grp=(f"QGroupBox{{color:{C['text']};font-family:'Courier New',monospace;font-size:12px;"
               f"font-weight:bold;border:1px solid {brd};border-radius:6px;margin-top:8px;padding-top:4px;}}"
               f"QGroupBox::title{{subcontrol-origin:margin;left:8px;padding:0 4px;color:{C['text']};}}")
        q_lbl=(f"QLabel{{color:{C['text']};font-family:'Courier New',monospace;font-size:11px;}}")
        q_btn=(f"QPushButton{{background:{pan};color:{C['q_classical']};border:1px solid {C['q_classical']};"
               f"border-radius:4px;font-family:'Courier New',monospace;font-size:12px;font-weight:bold;padding:5px 12px;}}"
               f"QPushButton:hover{{background:{C['q_classical']};color:{pan};}}")
        q_cbo=(f"QComboBox{{background:{pan};color:{C['text']};border:1px solid {brd};border-radius:4px;"
               f"padding:4px 8px;font-family:'Courier New',monospace;font-size:12px;}}"
               f"QComboBox QAbstractItemView{{background:{pan};color:{C['text']};"
               f"selection-background-color:{C['q_classical']};}}")
        q_sldr=(f"QSlider::groove:horizontal{{background:{bg};height:7px;border-radius:3px;}}"
                f"QSlider::handle:horizontal{{background:{C['q_classical']};width:16px;margin:-4px 0;border-radius:8px;}}")

        base=q_grp+q_lbl+q_btn+q_cbo+q_sldr

        self._back_btn.setStyleSheet(_btn_style(C["accent"],pan))
        self._title_lbl.setStyleSheet(f"color:{C['accent']};font-family:'Courier New',monospace;font-size:15px;font-weight:bold;letter-spacing:2px;")

        active=self._path_sel_enabled; in_path=self._mode=="path"; in_slit=self._mode=="slit"
        path_bg=C["q_classical"] if in_path else pan; slit_bg=C["q_btn_slit"] if in_slit else pan

        self.path_mode_btn.setStyleSheet(
            f"background:{path_bg};color:white;border:2px solid {C['q_classical']};border-radius:5px;"
            f"font-family:'Courier New',monospace;font-size:12px;font-weight:bold;padding:6px 12px;")
        self.slit_mode_btn.setStyleSheet(
            f"background:{slit_bg};color:white;border:2px solid {C['q_btn_slit']};border-radius:5px;"
            f"font-family:'Courier New',monospace;font-size:12px;font-weight:bold;padding:6px 12px;")

        sel_bg=C["q_dest"] if active else pan
        self.sel_btn.setStyleSheet(
            f"background:{sel_bg};color:white;border:1px solid {C['q_dest']};border-radius:4px;"
            f"font-family:'Courier New',monospace;font-size:12px;font-weight:bold;padding:5px 12px;")

        slit_btn_style=(f"background:{C['q_btn_slit']};color:white;border:none;border-radius:4px;"
                        f"font-family:'Courier New',monospace;font-size:11px;font-weight:bold;padding:6px 8px;")
        for b in (self.slits_inc,self.slits_dec,self.planes_inc,self.planes_dec):
            b.setStyleSheet(slit_btn_style)
        if hasattr(self, '_diff_btn'):
            diff_active = getattr(self, '_diffraction_on', False)
            diff_bg = C["q_btn_slit"] if diff_active else pan
            self._diff_btn.setStyleSheet(
                f"background:{diff_bg};color:white;border:1px solid {C['q_btn_slit']};border-radius:4px;"
                f"font-family:'Courier New',monospace;font-size:11px;font-weight:bold;padding:6px 8px;")
        if hasattr(self, '_det_up_btn'):
            det_style = (f"background:{pan};color:{C['q_slit_screen']};border:1px solid {C['q_slit_screen']};"
                         f"border-radius:4px;font-family:'Courier New',monospace;font-size:11px;font-weight:bold;padding:5px 8px;")
            self._det_up_btn.setStyleSheet(det_style)
            self._det_down_btn.setStyleSheet(det_style)
        big_lbl=(f"color:{C['q_btn_slit']};font-size:26pt;font-weight:bold;font-family:'Courier New';")
        self.slits_val.setStyleSheet(big_lbl); self.planes_val.setStyleSheet(big_lbl)

        for grp in (self.findChildren(QGroupBox)):
            grp.setStyleSheet(q_grp)
        for lbl in self.findChildren(QLabel):
            if lbl not in (self._title_lbl,self.mass_label,self._eq_label,self.slits_val,self.planes_val,self._slit_info_lbl):
                lbl.setStyleSheet(f"color:{C['text']};font-family:'Courier New',monospace;font-size:11px;")
        self.mass_label.setStyleSheet(f"color:{C['q_classical']};font-family:'Courier New',monospace;font-size:13px;font-weight:bold;")
        self._slit_info_lbl.setStyleSheet(f"color:{C['text']};font-family:'Courier New',monospace;font-size:10px;")

        self.clr_sel_btn.setStyleSheet(q_btn)
        self.classical_btn.setStyleSheet(q_btn)
        self.pot_combo.setStyleSheet(q_cbo)
        self.slider.setStyleSheet(q_sldr)
        self.mass_dec.setStyleSheet(q_btn); self.mass_inc.setStyleSheet(q_btn)

        for scene,bg_col in [(self.diagram_scene,C["bg"]),(self.phasor_scene,C["bg"]),
                              (self._slit_diag_scene,C["bg"]),(self._slit_phasor_scene,C["bg"])]:
            scene.setBackgroundBrush(QBrush(QColor(bg_col)))
        for view in (self.diagram_view,self.phasor_view,self._slit_diag_view,self._slit_phasor_view):
            view.setStyleSheet(f"QGraphicsView{{background-color:{C['bg']};border:1px solid {brd};border-radius:4px;}}")

        self._phasor_bg_rect.setBrush(QBrush(_q_color("q_phasor_bg")))
        self._phasor_circle.setPen(QPen(_q_color("q_circle"),1,Qt.PenStyle.DotLine))
        self._resultant_line.setPen(QPen(_q_color("q_resultant"),3))
        self._resultant_head.setBrush(QBrush(_q_color("q_resultant")))
        self.src_item.apply_theme(); self.dst_item.apply_theme()

        self._sp_bg_rect.setBrush(QBrush(_q_color("q_phasor_bg")))
        self._sp_bg_rect.setPen(QPen(Qt.PenStyle.NoPen))
        self._sp_circle.setPen(QPen(_q_color("q_circle"), 1, Qt.PenStyle.DotLine))
        if hasattr(self, '_sp_unit_circle'):
            self._sp_unit_circle.setPen(QPen(_q_color("q_circle"), 1, Qt.PenStyle.DotLine))
        self._sp_res_line.setPen(QPen(_q_color("q_resultant"), 3))
        self._sp_res_head.setBrush(QBrush(_q_color("q_resultant")))

        try:
            px=_render_latex(_q_color("q_eq"),230)
            self._eq_label.setPixmap(px); self._eq_label.setMinimumHeight(px.height()+4)
        except Exception: self._eq_label.setText("K = Σ exp(iS/ℏ)")
        self._eq_label.setStyleSheet(f"border:none;background:transparent;")

    def apply_theme(self):
        self._apply_styles(); self._update_paths()
        if self._mode=="slit": self._rebuild_slit()


# ═══════════════════════════════════════════════════════════════════════════════
#  ██  MAIN WINDOW
# ═══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Physics Visualizer")
        self.setMinimumSize(1240, 800)
        self._dark = True

        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        # Pages:  0=home  1=classical  2=quantum
        self._home = HomeScreen(
            on_classical=lambda: self._go(1),
            on_quantum  =lambda: self._go(2),
        )
        self._classical = ClassicalWidget(on_back=lambda: self._go(0))
        self._quantum   = QuantumWidget(on_back=lambda: self._go(0))

        self._stack.addWidget(self._home)       # 0
        self._stack.addWidget(self._classical)  # 1
        self._stack.addWidget(self._quantum)    # 2

        self._apply_app_palette()
        self._quantum._initialized = True
        self._quantum._apply_styles()
        self._quantum._update_paths()

        # Theme toggle shortcut via title bar context or keyboard
        # Add a small theme toggle accessible from any screen
        self._add_theme_shortcut()

    def _add_theme_shortcut(self):
        # Floating theme button in status bar area
        from PySide6.QtWidgets import QStatusBar
        sb = QStatusBar(); self.setStatusBar(sb)
        theme_btn = QPushButton("☀  Light Mode")
        theme_btn.setFixedWidth(140)
        theme_btn.clicked.connect(self._toggle_theme)
        theme_btn.setStyleSheet(_btn_style(C["accent"], C["panel"]))
        self._theme_btn = theme_btn
        sb.addPermanentWidget(theme_btn)
        sb.setStyleSheet(f"background:{C['panel']};border-top:1px solid {C['border']};")

    def _go(self, page: int):
        self._stack.setCurrentIndex(page)

    def _toggle_theme(self):
        self._dark = not self._dark
        apply_theme(self._dark)
        icon = "☀  Light Mode" if self._dark else "🌙  Dark Mode"
        self._theme_btn.setText(icon)
        self._apply_app_palette()
        self._refresh_all()

    def _apply_app_palette(self):
        app = QApplication.instance()
        pal = QPalette()
        pal.setColor(QPalette.ColorRole.Window,          QColor(C["bg"]))
        pal.setColor(QPalette.ColorRole.WindowText,      QColor(C["text"]))
        pal.setColor(QPalette.ColorRole.Base,            QColor(C["panel"]))
        pal.setColor(QPalette.ColorRole.AlternateBase,   QColor(C["panel"]))
        pal.setColor(QPalette.ColorRole.Text,            QColor(C["text"]))
        pal.setColor(QPalette.ColorRole.Button,          QColor(C["panel"]))
        pal.setColor(QPalette.ColorRole.ButtonText,      QColor(C["text"]))
        pal.setColor(QPalette.ColorRole.Highlight,       QColor(C["accent"]))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor(C["bg"]))
        app.setPalette(pal)
        self.setStyleSheet(f"QMainWindow{{background:{C['bg']};}} QStatusBar{{background:{C['panel']};border-top:1px solid {C['border']};}}")

    def _refresh_all(self):
        cur = self._stack.currentIndex()   # remember current page

        # Rebuild home widget in place (it's pure style, cheapest to recreate)
        old_home = self._home
        self._home = HomeScreen(
            on_classical=lambda: self._go(1),
            on_quantum  =lambda: self._go(2),
        )
        self._stack.insertWidget(0, self._home)
        self._stack.removeWidget(old_home); old_home.deleteLater()

        self._classical.apply_styles()
        self._classical.fig_points.set_facecolor(C["plot_bg"])
        self._classical.fig_table.set_facecolor(C["plot_bg"])
        self._classical._request_update()

        self._quantum.apply_theme()

        self._theme_btn.setStyleSheet(_btn_style(C["accent"], C["panel"]))
        self.setStyleSheet(f"QMainWindow{{background:{C['bg']};}} QStatusBar{{background:{C['panel']};border-top:1px solid {C['border']};}}")
        self.statusBar().setStyleSheet(f"background:{C['panel']};border-top:1px solid {C['border']};")

        # Stay on whichever page was open — never jump to home
        self._stack.setCurrentIndex(cur)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()