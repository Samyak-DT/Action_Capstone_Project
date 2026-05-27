An interactive desktop application for exploring two foundational pillars of physics — **Classical Mechanics** (via the Principle of Stationary Action) and **Quantum Mechanics** (via the Feynman Path Integral and Double-Slit Experiment) — through live, draggable visualisations.

---

## Table of Contents

1. [What This App Does](#what-this-app-does)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [App Structure](#app-structure)
5. [Classical Mechanics Module](#classical-mechanics-module)
    - [The Physics](#the-physics-classical)
    - [How to Use It](#how-to-use-classical)
    - [Function Reference — Classical](#function-reference--classical)
6. [Quantum Mechanics Module](#quantum-mechanics-module)
    - [The Physics](#the-physics-quantum)
    - [Path Integral Mode](#path-integral-mode)
    - [Double-Slit Mode](#double-slit-mode)
    - [Function Reference — Quantum](#function-reference--quantum)
7. [Theme System](#theme-system)
    - [Function Reference — Theme](#function-reference--theme)
8. [Code Organisation](#code-organisation)
9. [Known Limitations](#known-limitations)
10. [Dependency Notes](#dependency-notes)

---

## What This App Does

|Module|Concept visualised|Key interaction|
|---|---|---|
|**Classical Mechanics**|Euler-Lagrange equations; action S = ∫(T−V)dt|Place waypoints; watch EL path update live|
|**Quantum Path Integral**|Feynman propagator K = Σ e^(iS/ℏ)|Drag source/destination; observe phasor chain|
|**Double-Slit Experiment**|Interference from N slits across M planes|Add slits/planes; drag detector; toggle diffraction|

---

## Installation

```bash
# Python 3.10+ recommended
pip install PySide6 matplotlib numpy Pillow
```

> **Note:** `scipy` is **not** required. The app uses only analytic solutions (no numerical ODE solving).

---

## Quick Start

```bash
python physics_visualizer.py
```

The home screen appears. Click **OPEN →** on either card to enter a simulation. Press **← Home** at any time to return. Toggle **☀ Light Mode / 🌙 Dark Mode** in the status bar at the bottom.

---

## App Structure

```
physics_visualizer.py
│
├── SECTION 1  — Theme system (palettes, apply_theme, C dict)
├── SECTION 2  — Shared style helpers (_btn_style, _combo_style, …)
├── SECTION 3  — HomeScreen widget
│
├── SECTION 4  — Classical physics helpers (pure functions, no Qt)
├── SECTION 5  — ClassicalWidget
│
├── SECTION 6  — Quantum physics helpers (pure functions + graphics utils)
├── SECTION 7  — Custom graphics items (DraggablePoint, ClickablePath)
├── SECTION 8  — QuantumWidget
│
├── SECTION 9  — MainWindow
└── Entry point — main()
```

The code is split so that **physics logic lives in pure functions** (Sections 4 and 6) that are completely independent of Qt, making them easy to read, test, or reuse.

---

## Classical Mechanics Module

### The Physics (Classical)

The **action** of a path x(t) between fixed endpoints is:

```
S = ∫ L dt     where  L = T − V  (Lagrangian)
              T = ½ ẋ²  (kinetic energy, mass = 1)
              V = V(x)   (potential energy)
```

The **Euler-Lagrange equations** give the path of stationary action — the one nature actually takes. This app discretises the action as:

```
S ≈ Σᵢ  ( ½(Δxᵢ/Δtᵢ)² − V(x̄ᵢ) ) · Δtᵢ
```

Two potentials are supported:

|Name|V(x)|EL solution|
|---|---|---|
|Free particle|0|Straight line (linear interpolation)|
|Gravity|g·x|Parabola (projectile motion)|

### How to Use (Classical)

|Action|Effect|
|---|---|
|**Left-click** on the canvas|Add a waypoint|
|**Right-click** on a point|Remove it (or clear all if ≤ 2 remain)|
|**Drag** a point|Move it; action readout updates in real time|
|**Scroll wheel**|Zoom in / out|
|**Middle-button drag**|Pan the view|
|**Click a table row**|Highlight the corresponding path segment|
|**⊙ Fit View**|Zoom to show all points and the EL path|
|**✕ Clear**|Remove all points|
|**g slider**|Adjust gravitational acceleration (−20 to +20, only when Gravity is selected)|

The **action readout turns green** when your path is within 5 % of the EL minimum. The **closest-ever path** (purple) is remembered across drags so you can see your best attempt.

## Quantum Mechanics Module

### The Physics (Quantum)

Each path contributes a **phasor** (unit complex number) whose angle is the classical action of that path divided by ℏ. The resultant of all phasors gives the quantum amplitude; its squared magnitude is the probability.

In the **classical limit** (many paths / large action), only paths near the stationary-action path contribute coherently — all others cancel by destructive interference. This is exactly where quantum mechanics reduces to classical mechanics.

### Path Integral Mode

- **41 fan paths** are drawn between a draggable source (green) and destination (red).
- Each path's action is computed analytically for the chosen potential (free or linear gravity).
- The **phasor chain** below shows each e^(iS/ℏ) contribution as a coloured arrow; the gold arrow is the resultant K.
- The **closest path to classical** (thick grey line) is highlighted — it has the smallest deviation from the stationary-action trajectory.
- Individual paths can be **selected** (click with Select Paths ON) to highlight them in both the diagram and the phasor chain.

### Double-Slit Mode

- Up to **8 slits** across **4 planes** (up to 8⁴ = 4096 paths).
- **Intensity** on the screen is computed with a fully NumPy-vectorised algorithm — no Python loops over paths.
- The **detector dot (D)** is draggable directly on the diagram, or nudgeable with ▲/▼ buttons (hold for continuous movement).
- **Diffraction ON** applies a sinc envelope per slit (single-slit diffraction modulating the multi-slit interference).
- The phasor chain updates to show the amplitude at the detector position.


## Code Organisation

|Section|Contents|Qt dependency|
|---|---|---|
|1 — Theme|Palettes, `apply_theme`, `C` dict|No (only `rcParams`)|
|2 — Style helpers|Stylesheet string functions|No|
|3 — HomeScreen|Card-grid landing page|Yes|
|4 — Classical physics|`action_integral`, `el_path_*`, potentials|**No**|
|5 — ClassicalWidget|Full classical-mechanics UI|Yes|
|6 — Quantum physics|`_compute_action_quantum`, `_render_latex`, helpers|Minimal|
|7 — Graphics items|`DraggablePoint`, `ClickablePath`, `SlitDiagramView`|Yes|
|8 — QuantumWidget|Full quantum-mechanics UI|Yes|
|9 — MainWindow|App shell, navigation, theme toggle|Yes|

## Dependency Notes

|Package|Used for|
|---|---|
|`PySide6`|All UI widgets, graphics scenes, timers|
|`matplotlib`|Phase-space scatter plot, energy table, LaTeX formula render|
|`numpy`|Vectorised action integrals, intensity calculation, distance transforms|
|`Pillow`|Converting matplotlib PNG buffer → `QPixmap` for the formula label|
