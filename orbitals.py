"""
Hydrogen-like orbital visualizer

Simulates and visualizes 3D standing-wave patterns (ψ) and probability density (|ψ|^2)
for a few hydrogen-like orbitals: 1s, 2s, 2p, 3d_z^2, 4f_z^3.

Features:
- Nucleus at origin (0,0,0)
- ψ sign (phase) shown with color (red/blue) -> nodes & antinodes
- |ψ|^2 shown with intensity on a second subplot
- Shapes:
    1s      (n=1, l=0)
    2s      (n=2, l=0)
    2p_z    (n=2, l=1)
    2p_x    (n=2, l=1)
    2p_y    (n=2, l=1)
    3d_z2   (n=3, l=2)
    4f_z3   (n=4, l=3)

This is *shape correct*, but does not care about exact normalization constants.
All units are in Bohr radii (a0 = 1) by convention.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (needed for 3D plotting)


# -----------------------------
# Helpers: geometry & plotting
# -----------------------------

def set_axes_equal(ax):
    """
    Make axes of 3D plot have equal scale so orbitals are not distorted.
    """
    x_limits = ax.get_xlim3d()
    y_limits = ax.get_ylim3d()
    z_limits = ax.get_zlim3d()

    x_range = abs(x_limits[1] - x_limits[0])
    x_middle = np.mean(x_limits)
    y_range = abs(y_limits[1] - y_limits[0])
    y_middle = np.mean(y_limits)
    z_range = abs(z_limits[1] - z_limits[0])
    z_middle = np.mean(z_limits)

    plot_radius = 0.5 * max([x_range, y_range, z_range])

    ax.set_xlim3d([x_middle - plot_radius, x_middle + plot_radius])
    ax.set_ylim3d([y_middle - plot_radius, y_middle + plot_radius])
    ax.set_zlim3d([z_middle - plot_radius, z_middle + plot_radius])


def sample_points_in_sphere(n_points, r_max):
    """
    Sample random points uniformly inside a sphere of radius r_max.
    Returns x, y, z, r, theta, phi.
    """
    # Sample radius with correct distribution for uniform volume
    u = np.random.rand(n_points)
    r = r_max * u ** (1.0 / 3.0)

    # Sample angles: theta (polar), phi (azimuth)
    cos_theta = 2 * np.random.rand(n_points) - 1  # uniform in [-1, 1]
    theta = np.arccos(cos_theta)
    phi = 2 * np.pi * np.random.rand(n_points)

    # Convert to Cartesian
    sin_theta = np.sin(theta)
    x = r * sin_theta * np.cos(phi)
    y = r * sin_theta * np.sin(phi)
    z = r * cos_theta

    return x, y, z, r, theta, phi


# -----------------------------
# Hydrogen-like orbital shapes
# -----------------------------
# We ignore exact normalization; only relative shape matters.


def psi_1s(r, theta, phi):
    # 1s: no angular dependence, no nodes
    return np.exp(-r)


def psi_2s(r, theta, phi):
    # 2s: one radial node around r ~ 2 (in a0 units)
    return (2.0 - r) * np.exp(-r / 2.0)


def psi_2p_z(r, theta, phi):
    # 2p_z: ~ r * cos(theta) * e^{-r/2}; angular node = xy-plane
    return r * np.cos(theta) * np.exp(-r / 2.0)


def psi_2p_x(r, theta, phi):
    # 2p_x: oriented along x axis
    # x = r * sin(theta) * cos(phi)
    x = r * np.sin(theta) * np.cos(phi)
    return x * np.exp(-r / 2.0)


def psi_2p_y(r, theta, phi):
    # 2p_y: oriented along y axis
    y = r * np.sin(theta) * np.sin(phi)
    return y * np.exp(-r / 2.0)


def psi_3d_z2(r, theta, phi):
    # 3d_{z^2}: ~ r^2 * (3 cos^2(theta) - 1) * e^{-r/3}
    cos_t = np.cos(theta)
    return (r ** 2) * (3 * cos_t ** 2 - 1.0) * np.exp(-r / 3.0)


def psi_4f_z3(r, theta, phi):
    # 4f_{z^3}-type: ~ r^3 * (5 cos^3(theta) - 3 cos(theta)) * e^{-r/4}
    cos_t = np.cos(theta)
    return (r ** 3) * (5 * cos_t ** 3 - 3 * cos_t) * np.exp(-r / 4.0)


ORBITALS = {
    "1s": {
        "psi": psi_1s,
        "n": 1,
        "l": 0,
        "ml": 0,
        "description": "1s (n=1, l=0): spherical, no nodes."
    },
    "2s": {
        "psi": psi_2s,
        "n": 2,
        "l": 0,
        "ml": 0,
        "description": "2s (n=2, l=0): spherical, 1 radial node."
    },
    "2p_z": {
        "psi": psi_2p_z,
        "n": 2,
        "l": 1,
        "ml": 0,
        "description": "2p_z (n=2, l=1, m=0): two lobes, nodal plane (xy-plane)."
    },
    "2p_x": {
        "psi": psi_2p_x,
        "n": 2,
        "l": 1,
        "ml": 1,
        "description": "2p_x (n=2, l=1, m≈±1 combo): two lobes along x."
    },
    "2p_y": {
        "psi": psi_2p_y,
        "n": 2,
        "l": 1,
        "ml": 1,
        "description": "2p_y (n=2, l=1, m≈±1 combo): two lobes along y."
    },
    "3d_z2": {
        "psi": psi_3d_z2,
        "n": 3,
        "l": 2,
        "ml": 0,
        "description": "3d_{z^2} (n=3, l=2, m=0): clover + donut, angular nodes (cones)."
    },
    "4f_z3": {
        "psi": psi_4f_z3,
        "n": 4,
        "l": 3,
        "ml": 0,
        "description": "4f_{z^3}-like (n=4, l=3, m=0): multi-lobed, several nodes."
    },
}


# -----------------------------
# Main visualization function
# -----------------------------

def visualize_orbital(name="2p_z",
                      n_points=150000,
                      r_max=20.0,
                      top_fraction=0.03):
    """
    Visualize a chosen orbital as 3D standing wave (ψ) and |ψ|^2.

    Parameters
    ----------
    name : str
        One of ORBITALS keys (e.g. '1s', '2s', '2p_z', '3d_z2', '4f_z3').
    n_points : int
        Number of random sample points in the sphere.
    r_max : float
        Radius of the sampling sphere in Bohr radii.
    top_fraction : float
        Fraction of points with highest |ψ|^2 to display (for clarity).
    """
    if name not in ORBITALS:
        raise ValueError(f"Unknown orbital '{name}'. "
                         f"Available: {list(ORBITALS.keys())}")

    info = ORBITALS[name]
    psi_func = info["psi"]

    print(f"Generating orbital: {name}")
    print(f"  {info['description']}")

    # Sample points in 3D
    x, y, z, r, theta, phi = sample_points_in_sphere(n_points, r_max)

    # Evaluate wavefunction
    psi = psi_func(r, theta, phi)
    prob = psi ** 2

    # Keep only regions of high probability density
    prob_max = prob.max()
    if prob_max == 0:
        raise RuntimeError("All ψ are zero; something went wrong.")

    prob_norm = prob / prob_max
    threshold = np.quantile(prob_norm, 1.0 - top_fraction)

    mask = prob_norm >= threshold
    x = x[mask]
    y = y[mask]
    z = z[mask]
    psi = psi[mask]
    prob_norm = prob_norm[mask]

    print(f"  Keeping {mask.sum()} points out of {n_points} "
          f"({100 * mask.sum() / n_points:.1f}%)")

    # Color by sign of ψ
    colors_phase = np.where(psi >= 0, "red", "blue")
    sizes = 10 + 40 * prob_norm  # marker size ~ probability

    # Plot
    fig = plt.figure(figsize=(12, 6))

    # Left: wavefunction ψ with sign (nodes & antinodes)
    ax1 = fig.add_subplot(121, projection="3d")
    ax1.scatter(x, y, z, c=colors_phase, s=sizes, alpha=0.6, linewidths=0)

    ax1.set_title(f"{name}: wavefunction ψ (blue < 0, red > 0)")
    ax1.set_xlabel("x")
    ax1.set_ylabel("y")
    ax1.set_zlabel("z")
    ax1.scatter([0], [0], [0], c="black", s=50)  # nucleus at origin
    set_axes_equal(ax1)

    # Right: probability density |ψ|^2
    ax2 = fig.add_subplot(122, projection="3d")
    # Use |ψ|^2 as color scale
    sc = ax2.scatter(x, y, z, c=prob_norm, s=sizes, alpha=0.8,
                     cmap="viridis", linewidths=0)
    ax2.set_title(f"{name}: probability density |ψ|²")
    ax2.set_xlabel("x")
    ax2.set_ylabel("y")
    ax2.set_zlabel("z")
    ax2.scatter([0], [0], [0], c="black", s=50)  # nucleus
    set_axes_equal(ax2)

    # Colorbar for probability density
    cbar = fig.colorbar(sc, ax=ax2, shrink=0.7)
    cbar.set_label("Normalized |ψ|²")

    # Global annotations
    fig.suptitle(
        f"Hydrogen-like orbital: {name}  "
        f"(n={info['n']}, l={info['l']}, m_l={info['ml']})\n"
        f"{info['description']}",
        fontsize=12
    )

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # ----------------------------------------------------------
    # Change this string to explore different orbitals visually:
    #   "1s", "2s", "2p_z", "2p_x", "2p_y", "3d_z2", "4f_z3"
    # ----------------------------------------------------------
    orbital_to_show = "1s"

    # For lower orbitals you can reduce r_max; for 4f, you can increase it.
    visualize_orbital(name=orbital_to_show,
                      n_points=150000,
                      r_max=20.0,
                      top_fraction=0.03)
