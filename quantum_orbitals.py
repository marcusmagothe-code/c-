"""
Quantum Orbital Visualizer – Advanced Edition

What this does:
- Simulates hydrogen-like orbitals as 3D standing waves:
    1s, 2s, 2p_z, 3d_z^2, 4f_z^3
- Smoothly morphs from:
    1s → 2s → 2p_z → 3d_z^2 → 4f_z^3
- Visual splits:
    Top-left  : ψ(r, θ, φ) sign (red/blue) – nodes & antinodes
    Top-right : |ψ|^2 – probability cloud
    Bottom-left: radial probability 4π r^2 |R(r)|^2 for current pair
    Bottom-right: quantum numbers, node counts, explanation

Dependencies: numpy, matplotlib
Run:
    python quantum_orbitals.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401


# ============================================
#  Utility: equal aspect ratio for 3D axes
# ============================================

def set_axes_equal(ax):
    """Make 3D plot axes have equal scale."""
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


# ============================================
#  Sample points inside a sphere
# ============================================

def sample_points_in_sphere(n_points, r_max):
    """
    Sample random points uniformly inside a sphere of radius r_max.
    Returns:
        x, y, z, r, theta, phi
    where:
        r     = radius
        theta = polar angle (0..π)
        phi   = azimuthal angle (0..2π)
    """
    u = np.random.rand(n_points)
    r = r_max * u ** (1.0 / 3.0)

    cos_theta = 2 * np.random.rand(n_points) - 1
    theta = np.arccos(cos_theta)
    phi = 2 * np.pi * np.random.rand(n_points)

    sin_theta = np.sin(theta)
    x = r * sin_theta * np.cos(phi)
    y = r * sin_theta * np.sin(phi)
    z = r * cos_theta

    return x, y, z, r, theta, phi


# ============================================
#  Wavefunctions ψ(r, θ, φ)
#  (Shape-correct hydrogen-like orbitals)
# ============================================

def psi_1s(r, theta, phi):
    # 1s ~ e^{-r} (spherical, no nodes)
    return np.exp(-r)


def psi_2s(r, theta, phi):
    # 2s ~ (2 - r) e^{-r/2} (spherical, 1 radial node)
    return (2.0 - r) * np.exp(-r / 2.0)


def psi_2p_z(r, theta, phi):
    # 2p_z ~ r cosθ e^{-r/2} (angular node: xy-plane)
    return r * np.cos(theta) * np.exp(-r / 2.0)


def psi_3d_z2(r, theta, phi):
    # 3d_{z^2} ~ r^2 (3 cos^2θ - 1) e^{-r/3}
    cos_t = np.cos(theta)
    return (r ** 2) * (3 * cos_t ** 2 - 1.0) * np.exp(-r / 3.0)


def psi_4f_z3(r, theta, phi):
    # 4f_{z^3}-like ~ r^3 (5 cos^3θ - 3 cosθ) e^{-r/4}
    cos_t = np.cos(theta)
    return (r ** 3) * (5 * cos_t ** 3 - 3 * cos_t) * np.exp(-r / 4.0)


# Orbital registry
ORBITALS = {
    "1s": {
        "psi": psi_1s,
        "n": 1,
        "l": 0,
        "ml": 0,
        "description": "1s: spherical cloud, no nodes.",
    },
    "2s": {
        "psi": psi_2s,
        "n": 2,
        "l": 0,
        "ml": 0,
        "description": "2s: spherical, 1 radial node (inner 'hole').",
    },
    "2p_z": {
        "psi": psi_2p_z,
        "n": 2,
        "l": 1,
        "ml": 0,
        "description": "2p_z: two lobes along z, nodal plane at z = 0.",
    },
    "3d_z2": {
        "psi": psi_3d_z2,
        "n": 3,
        "l": 2,
        "ml": 0,
        "description": "3d_{z^2}: clover + donut; 2 angular nodes.",
    },
    "4f_z3": {
        "psi": psi_4f_z3,
        "n": 4,
        "l": 3,
        "ml": 0,
        "description": "4f_{z^3}-like: complex multi-lobed structure.",
    },
}

# Order of morphing
SEQUENCE = ["1s", "2s", "2p_z", "3d_z2", "4f_z3"]


# ============================================
#  Radial probability 4π r² |R(r)|² (1D)
# ============================================

def R_1s(r):
    return np.exp(-r)


def R_2s(r):
    return (2.0 - r) * np.exp(-r / 2.0)


def R_2p(r):
    return r * np.exp(-r / 2.0)


def R_3d(r):
    return (r ** 2) * np.exp(-r / 3.0)


def R_4f(r):
    return (r ** 3) * np.exp(-r / 4.0)


# Map orbitals to radial base types
RADIAL_BASE = {
    "1s": "1s",
    "2s": "2s",
    "2p_z": "2p",
    "3d_z2": "3d",
    "4f_z3": "4f",
}

RADIAL_FUNCS = {
    "1s": R_1s,
    "2s": R_2s,
    "2p": R_2p,
    "3d": R_3d,
    "4f": R_4f,
}


def radial_probability(name, r_grid):
    """
    Compute shape of radial probability density 4π r^2 |R(r)|^2
    for a given orbital name, normalized to max=1.
    """
    base = RADIAL_BASE[name]
    R = RADIAL_FUNCS[base](r_grid)
    P = (r_grid ** 2) * np.abs(R) ** 2
    if P.max() > 0:
        P = P / P.max()
    return P


def count_nodes(n, l):
    """Return (radial_nodes, angular_nodes)."""
    radial = n - l - 1
    angular = l
    return radial, angular


# ============================================
#  Main visualizer class
# ============================================

class OrbitalAnimator:
    def __init__(self,
                 n_points=100000,
                 r_max=20.0,
                 top_fraction=0.02,
                 stage_frames=80):
        self.n_points = n_points
        self.r_max = r_max
        self.top_fraction = top_fraction
        self.stage_frames = stage_frames

        self.sequence = SEQUENCE
        self.n_stages = len(self.sequence) - 1
        self.total_frames = self.n_stages * self.stage_frames

        # Sample geometry once
        self.x, self.y, self.z, self.r, self.theta, self.phi = \
            sample_points_in_sphere(self.n_points, self.r_max)

        # Precompute ψ for all orbitals on same points
        self.psi_all = {}
        for name, info in ORBITALS.items():
            print(f"Precomputing ψ for {name} ...")
            psi_func = info["psi"]
            self.psi_all[name] = psi_func(self.r, self.theta, self.phi)

        # Prepare radial grid
        self.r_line = np.linspace(0, self.r_max, 400)
        self.radial_all = {}
        for name in ORBITALS:
            self.radial_all[name] = radial_probability(name, self.r_line)

        # Build figure and artists
        self.fig, self.ax_psi, self.ax_prob, self.ax_radial, self.ax_text = \
            self._build_figure()

        self.scatter_psi = None
        self.scatter_prob = None
        self.line_radial_A = None
        self.line_radial_B = None
        self.text_box = None

        self._init_artists()

    # -----------------------------
    # Figure layout
    # -----------------------------
    def _build_figure(self):
        fig = plt.figure(figsize=(12, 9))

        # 2x2 grid:
        #  (1,1): ψ sign (3D)
        #  (1,2): |ψ|² (3D)
        #  (2,1): radial probability (1D)
        #  (2,2): quantum info text
        ax_psi = fig.add_subplot(221, projection="3d")
        ax_prob = fig.add_subplot(222, projection="3d")
        ax_radial = fig.add_subplot(223)
        ax_text = fig.add_subplot(224)

        # Text axis – no ticks
        ax_text.axis("off")

        return fig, ax_psi, ax_prob, ax_radial, ax_text

    # -----------------------------
    # Compute frame data
    # -----------------------------
    def _frame_info(self, frame):
        """
        For a given frame index, return:
            A, B, alpha, psi_interp, prob_norm, mask
        where:
            psi_interp = (1-alpha)*ψ_A + alpha*ψ_B
        """
        stage = min(frame // self.stage_frames, self.n_stages - 1)
        alpha = (frame % self.stage_frames) / (self.stage_frames - 1)

        name_A = self.sequence[stage]
        name_B = self.sequence[stage + 1]

        psi_A = self.psi_all[name_A]
        psi_B = self.psi_all[name_B]
        psi_interp = (1.0 - alpha) * psi_A + alpha * psi_B

        prob = psi_interp ** 2
        prob_max = prob.max()
        if prob_max == 0:
            prob_norm = prob
        else:
            prob_norm = prob / prob_max

        # Keep top fraction of probability for clarity
        threshold = np.quantile(prob_norm, 1.0 - self.top_fraction)
        mask = prob_norm >= threshold

        return name_A, name_B, alpha, psi_interp, prob_norm, mask

    # -----------------------------
    # Initialize artists
    # -----------------------------
    def _init_artists(self):
        # Use frame 0 to initialize scatter + radial + text
        name_A, name_B, alpha, psi_interp, prob_norm, mask = \
            self._frame_info(0)

        x = self.x[mask]
        y = self.y[mask]
        z = self.z[mask]
        psi_vals = psi_interp[mask]
        prob_vals = prob_norm[mask]

        colors_phase = np.where(psi_vals >= 0, "red", "blue")
        sizes = 10 + 50 * prob_vals

        # Top-left: ψ sign
        self.scatter_psi = self.ax_psi.scatter(
            x, y, z,
            c=colors_phase,
            s=sizes,
            alpha=0.6,
            linewidths=0,
        )
        self.ax_psi.scatter([0], [0], [0], c="black", s=50)  # nucleus
        self.ax_psi.set_title("Wavefunction ψ: red = +, blue = –")
        self.ax_psi.set_xlabel("x")
        self.ax_psi.set_ylabel("y")
        self.ax_psi.set_zlabel("z")
        set_axes_equal(self.ax_psi)

        # Top-right: |ψ|^2 (probability)
        self.scatter_prob = self.ax_prob.scatter(
            x, y, z,
            c=prob_vals,
            s=sizes,
            alpha=0.8,
            cmap="viridis",
            linewidths=0,
        )
        self.ax_prob.scatter([0], [0], [0], c="black", s=50)
        self.ax_prob.set_title("Probability density |ψ|²")
        self.ax_prob.set_xlabel("x")
        self.ax_prob.set_ylabel("y")
        self.ax_prob.set_zlabel("z")
        set_axes_equal(self.ax_prob)

        cbar = self.fig.colorbar(self.scatter_prob, ax=self.ax_prob, shrink=0.8)
        cbar.set_label("Normalized |ψ|²")

        # Bottom-left: radial probabilities for A and B
        P_A = self.radial_all[name_A]
        P_B = self.radial_all[name_B]

        (self.line_radial_A,) = self.ax_radial.plot(
            self.r_line, P_A, label=f"{name_A}", linewidth=2
        )
        (self.line_radial_B,) = self.ax_radial.plot(
            self.r_line, P_B, linestyle="--", label=f"{name_B}", linewidth=2
        )
        self.ax_radial.set_ylim(0, 1.05)
        self.ax_radial.set_xlim(0, self.r_max)
        self.ax_radial.set_xlabel("r (a₀ units)")
        self.ax_radial.set_ylabel("Relative radial probability")
        self.ax_radial.legend()
        self.ax_radial.set_title("Radial probability 4π r² |R(r)|²")

        # Bottom-right: text info
        info_A = ORBITALS[name_A]
        info_B = ORBITALS[name_B]
        rn_A, an_A = count_nodes(info_A["n"], info_A["l"])
        rn_B, an_B = count_nodes(info_B["n"], info_B["l"])

        text_str = self._make_text_block(
            name_A, info_A, rn_A, an_A,
            name_B, info_B, rn_B, an_B,
            alpha,
        )
        self.text_box = self.ax_text.text(
            0.02, 0.98, text_str,
            transform=self.ax_text.transAxes,
            va="top",
            fontsize=10,
        )

        self.fig.suptitle(
            "Hydrogen-like Orbitals as 3D Standing Waves\n"
            "Morphing 1s → 2s → 2p_z → 3d_z² → 4f_z³",
            fontsize=14,
        )

    # -----------------------------
    # Text content
    # -----------------------------
    def _make_text_block(self,
                         name_A, info_A, rn_A, an_A,
                         name_B, info_B, rn_B, an_B,
                         alpha):
        blend_pct = int(alpha * 100)
        txt = []
        txt.append(f"Blending: {name_A}  →  {name_B}   ({blend_pct}% towards {name_B})")
        txt.append("")
        txt.append(f"{name_A}: n={info_A['n']}, l={info_A['l']}, mₗ={info_A['ml']}")
        txt.append(f"  Radial nodes  : {rn_A}")
        txt.append(f"  Angular nodes : {an_A}")
        txt.append(f"  Shape         : {info_A['description']}")
        txt.append("")
        txt.append(f"{name_B}: n={info_B['n']}, l={info_B['l']}, mₗ={info_B['ml']}")
        txt.append(f"  Radial nodes  : {rn_B}")
        txt.append(f"  Angular nodes : {an_B}")
        txt.append(f"  Shape         : {info_B['description']}")
        txt.append("")
        txt.append("Nodes = regions where ψ = 0 → zero probability.")
        txt.append("Antinodes = |ψ| large → high |ψ|² → electron cloud.")
        txt.append("As n increases, more nodes → more complex standing waves.")
        return "\n".join(txt)

    # -----------------------------
    # Animation update function
    # -----------------------------
    def update(self, frame):
        name_A, name_B, alpha, psi_interp, prob_norm, mask = \
            self._frame_info(frame)

        x = self.x[mask]
        y = self.y[mask]
        z = self.z[mask]
        psi_vals = psi_interp[mask]
        prob_vals = prob_norm[mask]

        colors_phase = np.where(psi_vals >= 0, "red", "blue")
        sizes = 10 + 50 * prob_vals

        # Update ψ scatter
        self.scatter_psi._offsets3d = (x, y, z)
        self.scatter_psi.set_color(colors_phase)
        self.scatter_psi.set_sizes(sizes)

        # Update |ψ|² scatter
        self.scatter_prob._offsets3d = (x, y, z)
        self.scatter_prob.set_array(prob_vals)
        self.scatter_prob.set_sizes(sizes)

        # Rotate camera slowly
        az = 30 + frame * 0.7
        self.ax_psi.view_init(elev=25, azim=az)
        self.ax_prob.view_init(elev=25, azim=az + 20)

        # Update radial curves
        P_A = self.radial_all[name_A]
        P_B = self.radial_all[name_B]
        self.line_radial_A.set_ydata(P_A)
        self.line_radial_A.set_label(name_A)
        self.line_radial_B.set_ydata(P_B)
        self.line_radial_B.set_label(name_B)
        self.ax_radial.legend()

        # Update text
        info_A = ORBITALS[name_A]
        info_B = ORBITALS[name_B]
        rn_A, an_A = count_nodes(info_A["n"], info_A["l"])
        rn_B, an_B = count_nodes(info_B["n"], info_B["l"])

        text_str = self._make_text_block(
            name_A, info_A, rn_A, an_A,
            name_B, info_B, rn_B, an_B,
            alpha,
        )
        self.text_box.set_text(text_str)

        return (self.scatter_psi,
                self.scatter_prob,
                self.line_radial_A,
                self.line_radial_B,
                self.text_box)

    # -----------------------------
    # Run animation
    # -----------------------------
    def run(self):
        anim = FuncAnimation(
            self.fig,
            self.update,
            frames=self.total_frames,
            interval=60,  # ms between frames
            blit=False,
            repeat=True,
        )
        plt.tight_layout()
        plt.show()


# ============================================
#  Main entry point
# ============================================

if __name__ == "__main__":
    animator = OrbitalAnimator(
        n_points=100000,   # number of random 3D sample points
        r_max=20.0,        # radial extent (Bohr radii)
        top_fraction=0.001, # top fraction of |ψ|² to display
        stage_frames=144,   # frames per morph stage
    )
    animator.run()
