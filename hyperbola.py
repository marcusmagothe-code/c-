import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ============================================================
# CONFIG
# ============================================================
SAVE_GIF = True             # Set to False if you only want to view the animation
AXIS_MODE = "x"             # "x" => point moves along x-axis, "y" => along y-axis

# Hyperbola parameters: x^2/a^2 - y^2/b^2 = 1
a = 2.0
b = 1.0
c = np.sqrt(a**2 + b**2)    # distance of foci from centre

# ============================================================
# CREATE FIGURE
# ============================================================
fig, ax = plt.subplots(figsize=(8, 6))

# ---- 1. Draw the hyperbola branches ----
x = np.linspace(-8, 8, 2000)
mask = np.abs(x) > a  # outside the forbidden region |x| <= a

x_branch = x[mask]
y_branch = b * np.sqrt(x_branch**2 / a**2 - 1)

# Hyperbola branches (bright colours)
ax.plot(x_branch,  y_branch,  color="magenta",  lw=2, label="Hyperbola")
ax.plot(x_branch, -y_branch, color="magenta",  lw=2)

# ---- 2. Draw the asymptotes ----
# y = ± (b/a) x
y_asym = (b / a) * x
ax.plot(x,  y_asym,  color="lime",   lw=1.5, ls="--", label="Asymptotes")
ax.plot(x, -y_asym,  color="lime",   lw=1.5, ls="--")

# ---- 3. Plot the foci ----
F1 = (-c, 0)
F2 = ( c, 0)

ax.scatter(*F1, color="cyan", s=60, zorder=5, label="Foci")
ax.scatter(*F2, color="cyan", s=60, zorder=5)

ax.text(F1[0], F1[1] - 0.4, "F₁", color="cyan", ha="center", va="top", fontsize=10)
ax.text(F2[0], F2[1] - 0.4, "F₂", color="cyan", ha="center", va="top", fontsize=10)

# ---- 4. Plot the vertices on x-axis (special hyperbola points) ----
V1 = (-a, 0)
V2 = ( a, 0)
ax.scatter(*V1, color="yellow", s=50, zorder=6, label="Vertices")
ax.scatter(*V2, color="yellow", s=50, zorder=6)
ax.text(V1[0], V1[1] + 0.4, "V₁", color="yellow", ha="center", va="bottom", fontsize=10)
ax.text(V2[0], V2[1] + 0.4, "V₂", color="yellow", ha="center", va="bottom", fontsize=10)

# ============================================================
# ANIMATION SETUP
# ============================================================

# Moving point P on right branch (x > a)
x_anim = np.linspace(a + 0.1, 7.5, 300)
y_anim = b * np.sqrt(x_anim**2 / a**2 - 1)

# Time parameter for axis point
t = np.linspace(0, 1, len(x_anim))

# Axis point path
if AXIS_MODE == "x":
    # Move along x-axis from left to right
    axis_x = -8 + t * (8 - (-8))
    axis_y = np.zeros_like(axis_x)
else:
    # Move along y-axis from bottom to top
    axis_x = np.zeros_like(t)
    axis_y = -5 + t * (5 - (-5))

# Point on hyperbola
point, = ax.plot([], [], marker="o", color="orange", markersize=8, zorder=6, label="Moving point P")

# Axis point (square marker)
axis_point, = ax.plot([], [], marker="s", color="deepskyblue", markersize=7, zorder=6,
                      label=f"Axis point ({AXIS_MODE}-axis)")

# Lines from P to each focus
line_PF1, = ax.plot([], [], color="red",   lw=2, label="PF₁")
line_PF2, = ax.plot([], [], color="blue",  lw=2, label="PF₂")

# Text showing distances and |PF2 - PF1|
text_info = ax.text(
    0.02, 0.98, "",
    transform=ax.transAxes,
    ha="left", va="top",
    fontsize=10,
    color="white",
    bbox=dict(facecolor="black", alpha=0.6, boxstyle="round")
)

# ============================================================
# STYLE AXES
# ============================================================
ax.set_title("Hyperbola as a Locus: |PF₂ − PF₁| = 2a (Constant)", fontsize=14)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.axhline(0, color="white", lw=1)
ax.axvline(0, color="white", lw=1)
ax.set_xlim(-8, 8)
ax.set_ylim(-5, 5)
ax.set_aspect("equal", "box")
ax.grid(True, alpha=0.3)

ax.legend(loc="upper right")

# ============================================================
# ANIMATION FUNCTIONS
# ============================================================
def init():
    point.set_data([], [])
    axis_point.set_data([], [])
    line_PF1.set_data([], [])
    line_PF2.set_data([], [])
    text_info.set_text("")
    return point, axis_point, line_PF1, line_PF2, text_info

def update(frame):
    # Hyperbola point P
    xP = x_anim[frame]
    yP = y_anim[frame]

    point.set_data([xP], [yP])

    # Distances to foci
    d1 = np.sqrt((xP - F1[0])**2 + (yP - F1[1])**2)
    d2 = np.sqrt((xP - F2[0])**2 + (yP - F2[1])**2)
    diff = abs(d2 - d1)

    # Lines PF1 and PF2
    line_PF1.set_data([xP, F1[0]], [yP, F1[1]])
    line_PF2.set_data([xP, F2[0]], [yP, F2[1]])

    # Axis point position
    xA = axis_x[frame]
    yA = axis_y[frame]
    axis_point.set_data([xA], [yA])

    # Info text
    text_info.set_text(
        f"P(x, y) = ({xP:.2f}, {yP:.2f})\n"
        f"PF₁ = {d1:.3f}\n"
        f"PF₂ = {d2:.3f}\n"
        f"|PF₂ − PF₁| ≈ {diff:.3f}  (2a = {2*a:.1f})"
    )

    return point, axis_point, line_PF1, line_PF2, text_info

# ============================================================
# CREATE ANIMATION
# ============================================================
anim = FuncAnimation(
    fig, update, frames=len(x_anim),
    init_func=init, interval=30, blit=True, repeat=True
)

# ============================================================
# SAVE AS GIF (OPTIONAL) AND SHOW
# ============================================================
if SAVE_GIF:
    # Requires: pip install pillow
    anim.save("hyperbola_locus.gif", writer="pillow", fps=30)

plt.show()
