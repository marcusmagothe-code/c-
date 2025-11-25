import numpy as np
import matplotlib.pyplot as plt
from matplotlib import animation

# Ellipse parameters
a = 4.0  # semi-major axis
b = 2.0 # semi-minor axis
c = np.sqrt(a**2 - b**2)  # distance from center to each focus
sum_constant = 2 * a      # constant sum of distances

# Parametric angle values
num_frames = 1000
t = np.linspace(0, 2 * np.pi, num_frames)
x_ellipse = a * np.cos(t)
y_ellipse = b * np.sin(t)

# Foci positions
F1 = (-c, 0)
F2 = (c, 0)

# Set up figure and axis
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_aspect('equal', 'box')
ax.set_xlim(-a*1.6, a*1.6)
ax.set_ylim(-a*1.6, a*1.6)
ax.grid(True)

# Plot static elements
ellipse_line, = ax.plot(x_ellipse, y_ellipse, linewidth=1.5, label="Ellipse")
center_point, = ax.plot(0, 0, marker='o', markersize=5, label="Center C")
focus1_point, = ax.plot(F1[0], F1[1], marker='x', markersize=7, label="Focus F₁")
focus2_point, = ax.plot(F2[0], F2[1], marker='x', markersize=7, label="Focus F₂")

# Moving point and connecting lines
point_on_ellipse, = ax.plot([], [], marker='o', markersize=6, label="Point P")
line_F1P, = ax.plot([], [], linestyle='--', linewidth=1)
line_F2P, = ax.plot([], [], linestyle='--', linewidth=1)

# Text labels
text_info = ax.text(
    0.02, 0.98, "", transform=ax.transAxes,
    verticalalignment='top', fontsize=9
)

text_title = ax.text(
    0.5, 1.03,
    "Ellipse: Sum of Distances to Foci is Constant (d₁ + d₂ = 2a)",
    transform=ax.transAxes,
    ha='center', va='bottom', fontsize=11, fontweight='bold'
)

ax.legend(loc="lower left", fontsize=8)

def init():
    point_on_ellipse.set_data([], [])
    line_F1P.set_data([], [])
    line_F2P.set_data([], [])
    text_info.set_text("")
    return point_on_ellipse, line_F1P, line_F2P, text_info

def update(frame):
    # Current point on the ellipse
    x = x_ellipse[frame]
    y = y_ellipse[frame]
    point_on_ellipse.set_data([x], [y])

    # Distances to foci
    d1 = np.hypot(x - F1[0], y - F1[1])
    d2 = np.hypot(x - F2[0], y - F2[1])
    d_sum = d1 + d2

    # Update lines and text
    line_F1P.set_data([F1[0], x], [F1[1], y])
    line_F2P.set_data([F2[0], x], [F2[1], y])

    text_info.set_text(
        f"Center C = (0, 0)\n"
        f"Foci F₁ = ({F1[0]:.2f}, {F1[1]:.2f}),  F₂ = ({F2[0]:.2f}, {F2[1]:.2f})\n"
        f"Point P(t) = ({x:.2f}, {y:.2f})\n"
        f"d(F₁, P) = {d1:.3f}\n"
        f"d(F₂, P) = {d2:.3f}\n"
        f"d(F₁, P) + d(F₂, P) = {d_sum:.3f}  (≈ 2a = {sum_constant:.3f})"
    )

    return point_on_ellipse, line_F1P, line_F2P, text_info

# Create the animation
anim = animation.FuncAnimation(
    fig, update, init_func=init, frames=num_frames,
    interval=80, blit=True
)

# Save animation as GIF
gif_path = "ellipse_foci_animation.gif"
anim.save(gif_path, writer="pillow", fps=15)

print(f"Animation saved as {gif_path}")
