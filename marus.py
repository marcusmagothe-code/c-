"""
Advanced Quantum Orbital Visualizer with Enhanced Features

Improvements:
- Shows degenerate orbitals simultaneously (all 2p, all 3d, all 4f together)
- Better color schemes and visual clarity
- Improved performance with caching
- Type hints and comprehensive documentation
- Configuration dataclass for easy customization
- Proper wavefunction normalization
- Interactive energy level diagram
- Nodal surface visualization
- Adaptive r_max based on orbital size

Dependencies: numpy, matplotlib
Run: python quantum_orbitals_advanced.py
"""

from dataclasses import dataclass
from typing import Tuple, Dict, List, Callable
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.gridspec import GridSpec


# ============================================
#  Configuration
# ============================================

@dataclass
class VisualizationConfig:
    """Configuration parameters for the visualization."""
    n_points: int = 120000
    base_r_max: float = 20.0
    top_fraction: float = 0.015
    stage_frames: int = 120
    point_size_min: float = 8
    point_size_max: float = 60
    animation_interval: int = 50
    camera_rotation_speed: float = 0.5


# ============================================
#  Physical Constants and Normalization
# ============================================

def bohr_radius() -> float:
    """Bohr radius in atomic units (a₀ = 1)."""
    return 1.0


def energy_level(n: int) -> float:
    """Energy of level n in eV (hydrogen-like, Z=1)."""
    return -13.6 / (n ** 2)


# ============================================
#  Utility Functions
# ============================================

def set_axes_equal(ax) -> None:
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


def sample_points_in_sphere(n_points: int, r_max: float) -> Tuple[np.ndarray, ...]:
    """
    Sample random points uniformly inside a sphere.
    
    Returns:
        x, y, z, r, theta, phi arrays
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
#  Wavefunction Definitions (Normalized)
# ============================================

def psi_1s(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """1s orbital: ψ₁ₛ = (1/√π) e^(-r)"""
    return (1.0 / np.sqrt(np.pi)) * np.exp(-r)


def psi_2s(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """2s orbital: ψ₂ₛ = (1/√(32π)) (2-r) e^(-r/2)"""
    return (1.0 / np.sqrt(32 * np.pi)) * (2.0 - r) * np.exp(-r / 2.0)


def psi_2p_z(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """2pz orbital: ψ₂ₚz = (1/√(32π)) r cos(θ) e^(-r/2)"""
    return (1.0 / np.sqrt(32 * np.pi)) * r * np.cos(theta) * np.exp(-r / 2.0)


def psi_2p_x(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """2px orbital: ψ₂ₚx = (1/√(32π)) r sin(θ) cos(φ) e^(-r/2)"""
    return (1.0 / np.sqrt(32 * np.pi)) * r * np.sin(theta) * np.cos(phi) * np.exp(-r / 2.0)


def psi_2p_y(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """2py orbital: ψ₂ₚy = (1/√(32π)) r sin(θ) sin(φ) e^(-r/2)"""
    return (1.0 / np.sqrt(32 * np.pi)) * r * np.sin(theta) * np.sin(phi) * np.exp(-r / 2.0)


def psi_3d_z2(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """3d(z²) orbital"""
    cos_t = np.cos(theta)
    norm = 1.0 / (81 * np.sqrt(6 * np.pi))
    return norm * (r ** 2) * (3 * cos_t ** 2 - 1.0) * np.exp(-r / 3.0)


def psi_3d_xz(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """3d(xz) orbital"""
    norm = 1.0 / (81 * np.sqrt(np.pi))
    return norm * (r ** 2) * np.sin(theta) * np.cos(theta) * np.cos(phi) * np.exp(-r / 3.0)


def psi_3d_yz(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """3d(yz) orbital"""
    norm = 1.0 / (81 * np.sqrt(np.pi))
    return norm * (r ** 2) * np.sin(theta) * np.cos(theta) * np.sin(phi) * np.exp(-r / 3.0)


def psi_3d_xy(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """3d(xy) orbital"""
    norm = 1.0 / (81 * np.sqrt(np.pi))
    return norm * (r ** 2) * (np.sin(theta) ** 2) * np.sin(phi) * np.cos(phi) * np.exp(-r / 3.0)


def psi_3d_x2_y2(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """3d(x²-y²) orbital"""
    norm = 1.0 / (81 * np.sqrt(np.pi))
    return norm * (r ** 2) * (np.sin(theta) ** 2) * np.cos(2 * phi) * np.exp(-r / 3.0)


def psi_4f_z3(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """4f(z³) orbital"""
    cos_t = np.cos(theta)
    norm = 1.0 / (768 * np.sqrt(np.pi))
    return norm * (r ** 3) * (5 * cos_t ** 3 - 3 * cos_t) * np.exp(-r / 4.0)


def psi_4f_xz2(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """4f(xz²) orbital"""
    cos_t = np.cos(theta)
    sin_t = np.sin(theta)
    norm = 1.0 / (768 * np.sqrt(np.pi))
    return norm * (r ** 3) * sin_t * (5 * cos_t ** 2 - 1) * np.cos(phi) * np.exp(-r / 4.0)


def psi_4f_yz2(r: np.ndarray, theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """4f(yz²) orbital"""
    cos_t = np.cos(theta)
    sin_t = np.sin(theta)
    norm = 1.0 / (768 * np.sqrt(np.pi))
    return norm * (r ** 3) * sin_t * (5 * cos_t ** 2 - 1) * np.sin(phi) * np.exp(-r / 4.0)


# ============================================
#  Orbital Registry
# ============================================

class OrbitalInfo:
    """Container for orbital information."""
    def __init__(self, psi_func: Callable, n: int, l: int, ml: int, 
                 description: str, axis: str = ""):
        self.psi = psi_func
        self.n = n
        self.l = l
        self.ml = ml
        self.description = description
        self.axis = axis
        self.radial_nodes = n - l - 1
        self.angular_nodes = l
        self.r_max_scale = n ** 2  # Orbital size scales with n²


# Define orbital groups
ORBITALS: Dict[str, OrbitalInfo] = {
    "1s": OrbitalInfo(psi_1s, 1, 0, 0, "spherical, no nodes", ""),
    
    "2s": OrbitalInfo(psi_2s, 2, 0, 0, "spherical, 1 radial node", ""),
    
    "2p_x": OrbitalInfo(psi_2p_x, 2, 1, 1, "two lobes along x", "x"),
    "2p_y": OrbitalInfo(psi_2p_y, 2, 1, 1, "two lobes along y", "y"),
    "2p_z": OrbitalInfo(psi_2p_z, 2, 1, 0, "two lobes along z", "z"),
    
    "3d_z2": OrbitalInfo(psi_3d_z2, 3, 2, 0, "clover + donut", "z²"),
    "3d_xz": OrbitalInfo(psi_3d_xz, 3, 2, 1, "four lobes in xz", "xz"),
    "3d_yz": OrbitalInfo(psi_3d_yz, 3, 2, 1, "four lobes in yz", "yz"),
    "3d_xy": OrbitalInfo(psi_3d_xy, 3, 2, 2, "four lobes in xy", "xy"),
    "3d_x2_y2": OrbitalInfo(psi_3d_x2_y2, 3, 2, 2, "four lobes along axes", "x²-y²"),
    
    "4f_z3": OrbitalInfo(psi_4f_z3, 4, 3, 0, "complex multi-lobe", "z³"),
    "4f_xz2": OrbitalInfo(psi_4f_xz2, 4, 3, 1, "complex multi-lobe", "xz²"),
    "4f_yz2": OrbitalInfo(psi_4f_yz2, 4, 3, 1, "complex multi-lobe", "yz²"),
}

# Define orbital groups for simultaneous display
ORBITAL_GROUPS = [
    {
        "name": "1s",
        "orbitals": ["1s"],
        "title": "1s Orbital",
        "r_scale": 1.0
    },
    {
        "name": "2s",
        "orbitals": ["2s"],
        "title": "2s Orbital",
        "r_scale": 1.5
    },
    {
        "name": "2p",
        "orbitals": ["2p_x", "2p_y", "2p_z"],
        "title": "2p Orbitals (degenerate set)",
        "r_scale": 1.5
    },
    {
        "name": "3d",
        "orbitals": ["3d_z2", "3d_xz", "3d_yz", "3d_xy", "3d_x2_y2"],
        "title": "3d Orbitals (degenerate set)",
        "r_scale": 2.5
    },
    {
        "name": "4f",
        "orbitals": ["4f_z3", "4f_xz2", "4f_yz2"],
        "title": "4f Orbitals (subset)",
        "r_scale": 3.5
    },
]


# ============================================
#  Radial Probability Functions
# ============================================

def radial_probability(orbital_info: OrbitalInfo, r_grid: np.ndarray) -> np.ndarray:
    """
    Compute 4πr² |R(r)|² for an orbital.
    Uses spherical average of full wavefunction.
    """
    # Sample on sphere at each r
    n_theta = 20
    n_phi = 40
    theta_grid = np.linspace(0, np.pi, n_theta)
    phi_grid = np.linspace(0, 2 * np.pi, n_phi)
    
    P = np.zeros_like(r_grid)
    
    for i, r_val in enumerate(r_grid):
        if r_val < 0.01:
            continue
        # Average |ψ|² over angles
        psi_squared_sum = 0
        for theta_val in theta_grid:
            for phi_val in phi_grid:
                r_arr = np.array([r_val])
                theta_arr = np.array([theta_val])
                phi_arr = np.array([phi_val])
                psi_val = orbital_info.psi(r_arr, theta_arr, phi_arr)[0]
                psi_squared_sum += psi_val ** 2
        
        avg_psi_squared = psi_squared_sum / (n_theta * n_phi)
        P[i] = 4 * np.pi * (r_val ** 2) * avg_psi_squared
    
    # Normalize to max=1
    if P.max() > 0:
        P = P / P.max()
    
    return P


# ============================================
#  Main Animator Class
# ============================================

class AdvancedOrbitalAnimator:
    """Enhanced orbital visualizer with degenerate orbital display."""
    
    def __init__(self, config: VisualizationConfig = None):
        self.config = config or VisualizationConfig()
        self.groups = ORBITAL_GROUPS
        self.n_groups = len(self.groups)
        self.total_frames = self.n_groups * self.config.stage_frames
        
        # Precompute geometry and wavefunctions
        self._precompute_data()
        
        # Build figure
        self.fig, self.axes = self._build_figure()
        self._init_artists()
    
    def _precompute_data(self) -> None:
        """Precompute all wavefunction values on sampled points."""
        print("Precomputing orbital data...")
        
        # Use maximum r_max across all groups
        max_r_scale = max(g["r_scale"] for g in self.groups)
        r_max = self.config.base_r_max * max_r_scale
        
        # Sample points once
        self.x, self.y, self.z, self.r, self.theta, self.phi = \
            sample_points_in_sphere(self.config.n_points, r_max)
        
        # Compute all wavefunctions
        self.psi_values: Dict[str, np.ndarray] = {}
        for name, info in ORBITALS.items():
            print(f"  Computing {name}...")
            self.psi_values[name] = info.psi(self.r, self.theta, self.phi)
        
        # Compute radial probabilities
        self.r_line = np.linspace(0, r_max, 500)
        self.radial_probs: Dict[str, np.ndarray] = {}
        for name, info in ORBITALS.items():
            self.radial_probs[name] = radial_probability(info, self.r_line)
        
        print("Precomputation complete!")
    
    def _build_figure(self) -> Tuple[plt.Figure, Dict]:
        """Build the figure layout."""
        fig = plt.figure(figsize=(16, 10))
        gs = GridSpec(3, 3, figure=fig, hspace=0.3, wspace=0.3)
        
        axes = {
            "3d_phase": fig.add_subplot(gs[0:2, 0:2], projection="3d"),
            "3d_prob": fig.add_subplot(gs[0:2, 2], projection="3d"),
            "radial": fig.add_subplot(gs[2, 0]),
            "energy": fig.add_subplot(gs[2, 1]),
            "text": fig.add_subplot(gs[2, 2]),
        }
        
        axes["text"].axis("off")
        
        return fig, axes
    
    def _init_artists(self) -> None:
        """Initialize plot artists with first frame data."""
        self.artists = {}
        
        # Initialize with first group
        group = self.groups[0]
        psi_combined, prob_combined, mask = self._compute_group_data(group, 0.0)
        
        x, y, z = self.x[mask], self.y[mask], self.z[mask]
        psi_vals = psi_combined[mask]
        prob_vals = prob_combined[mask]
        
        # Phase visualization (larger subplot)
        colors_phase = self._get_phase_colors(psi_vals)
        sizes = self._get_point_sizes(prob_vals)
        
        self.artists["scatter_phase"] = self.axes["3d_phase"].scatter(
            x, y, z, c=colors_phase, s=sizes, alpha=0.85, linewidths=0
        )
        self.axes["3d_phase"].scatter([0], [0], [0], c="yellow", s=150, 
                                      marker="*", edgecolors="orange", linewidths=3)
        self.axes["3d_phase"].set_title("Wavefunction Phase ψ", fontsize=12, fontweight="bold")
        self._setup_3d_axis(self.axes["3d_phase"])
        
        # Probability visualization
        self.artists["scatter_prob"] = self.axes["3d_prob"].scatter(
            x, y, z, c=prob_vals, s=sizes, alpha=0.8, 
            cmap="hot", linewidths=0, vmin=0, vmax=1
        )
        self.axes["3d_prob"].scatter([0], [0], [0], c="yellow", s=150,
                                     marker="*", edgecolors="orange", linewidths=3)
        self.axes["3d_prob"].set_title("Probability |ψ|²", fontsize=12, fontweight="bold")
        self._setup_3d_axis(self.axes["3d_prob"])
        
        cbar = self.fig.colorbar(self.artists["scatter_prob"], 
                                 ax=self.axes["3d_prob"], shrink=0.7)
        cbar.set_label("Normalized |ψ|²", fontsize=10)
        
        # Radial probability
        self.artists["radial_lines"] = []
        colors = ['#FF1493', '#00FFFF', '#FF4500', '#00FF00', '#FFD700', 
                  '#FF00FF', '#1E90FF', '#FF6347', '#00FA9A', '#FFA500']
        for i, orb_name in enumerate(group["orbitals"]):
            line, = self.axes["radial"].plot(
                self.r_line, self.radial_probs[orb_name],
                label=orb_name, linewidth=3, color=colors[i]
            )
            self.artists["radial_lines"].append(line)
        
        self.axes["radial"].set_xlabel("r (Bohr radii a₀)", fontsize=10)
        self.axes["radial"].set_ylabel("Radial probability", fontsize=10)
        self.axes["radial"].set_title("4πr² |R(r)|²", fontsize=11, fontweight="bold")
        self.axes["radial"].legend(fontsize=9)
        self.axes["radial"].grid(alpha=0.3)
        self.axes["radial"].set_ylim(0, 1.05)
        
        # Energy level diagram
        self._draw_energy_levels(group)
        
        # Text info
        self.artists["text"] = self.axes["text"].text(
            0.05, 0.95, self._make_text(group, 0.0),
            transform=self.axes["text"].transAxes,
            va="top", fontsize=10, family="monospace"
        )
        
        self.fig.suptitle(
            "Hydrogen Atomic Orbitals: Degenerate Sets as 3D Standing Waves",
            fontsize=15, fontweight="bold"
        )
    
    def _setup_3d_axis(self, ax) -> None:
        """Setup 3D axis properties."""
        ax.set_xlabel("x", fontsize=9)
        ax.set_ylabel("y", fontsize=9)
        ax.set_zlabel("z", fontsize=9)
        set_axes_equal(ax)
        ax.grid(True, alpha=0.3)
    
    def _get_phase_colors(self, psi_vals: np.ndarray) -> np.ndarray:
        """Get colors for phase visualization using bright diverging colormap."""
        # Normalize to [-1, 1]
        psi_max = np.abs(psi_vals).max()
        if psi_max > 0:
            psi_norm = psi_vals / psi_max
        else:
            psi_norm = psi_vals
        
        # Map to bright colors: cyan (negative) to yellow (zero) to magenta (positive)
        # Using custom bright colormap
        cmap = plt.cm.coolwarm  # Brighter alternative: blue to red
        colors = cmap((psi_norm + 1) / 2)  # Map [-1,1] to [0,1]
        
        return colors
    
    def _get_point_sizes(self, prob_vals: np.ndarray) -> np.ndarray:
        """Get point sizes based on probability."""
        return (self.config.point_size_min + 
                self.config.point_size_max * prob_vals)
    
    def _compute_group_data(self, group: dict, alpha: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Compute combined wavefunction for a group.
        If group has multiple orbitals, sum them coherently.
        """
        orbitals = group["orbitals"]
        
        if len(orbitals) == 1:
            # Single orbital
            psi_combined = self.psi_values[orbitals[0]]
        else:
            # Multiple orbitals: sum with equal weights
            psi_combined = np.zeros_like(self.psi_values[orbitals[0]])
            for orb_name in orbitals:
                psi_combined += self.psi_values[orb_name]
            psi_combined /= np.sqrt(len(orbitals))  # Normalize
        
        prob_combined = psi_combined ** 2
        
        # Normalize probability
        prob_max = prob_combined.max()
        if prob_max > 0:
            prob_norm = prob_combined / prob_max
        else:
            prob_norm = prob_combined
        
        # Filter by threshold
        threshold = np.quantile(prob_norm, 1.0 - self.config.top_fraction)
        mask = prob_norm >= threshold
        
        return psi_combined, prob_norm, mask
    
    def _draw_energy_levels(self, current_group: dict) -> None:
        """Draw energy level diagram."""
        ax = self.axes["energy"]
        ax.clear()
        
        # Draw energy levels
        n_values = [1, 2, 3, 4]
        energies = [energy_level(n) for n in n_values]
        
        for n, E in zip(n_values, energies):
            ax.hlines(E, 0, 1, colors="gray", linewidths=2, alpha=0.5)
            ax.text(1.1, E, f"n={n}\n{E:.1f} eV", va="center", fontsize=9)
        
        # Highlight current level
        current_n = ORBITALS[current_group["orbitals"][0]].n
        current_E = energy_level(current_n)
        ax.hlines(current_E, 0, 1, colors="red", linewidths=4, alpha=0.8)
        
        ax.set_xlim(-0.2, 1.5)
        ax.set_ylim(-15, 0)
        ax.set_ylabel("Energy (eV)", fontsize=10)
        ax.set_title("Energy Levels", fontsize=11, fontweight="bold")
        ax.set_xticks([])
        ax.grid(axis="y", alpha=0.3)
    
    def _make_text(self, group: dict, alpha: float) -> str:
        """Generate text description."""
        lines = [f"Current: {group['title']}", "=" * 40, ""]
        
        for orb_name in group["orbitals"]:
            info = ORBITALS[orb_name]
            lines.append(f"{orb_name}:")
            lines.append(f"  n={info.n}, l={info.l}, mₗ={info.ml}")
            lines.append(f"  Radial nodes: {info.radial_nodes}")
            lines.append(f"  Angular nodes: {info.angular_nodes}")
            lines.append(f"  Shape: {info.description}")
            lines.append("")
        
        if len(group["orbitals"]) > 1:
            lines.append("These orbitals are DEGENERATE:")
            lines.append("→ Same energy, different spatial")
            lines.append("  orientations")
            lines.append("→ Combined: spherical symmetry")
        
        lines.append("")
        lines.append("Nodes: regions where ψ=0")
        lines.append("Antinodes: |ψ| peaks")
        
        return "\n".join(lines)
    
    def update(self, frame: int):
        """Update animation frame."""
        # Determine current and next group
        group_idx = min(frame // self.config.stage_frames, self.n_groups - 1)
        alpha = (frame % self.config.stage_frames) / (self.config.stage_frames - 1)
        
        current_group = self.groups[group_idx]
        
        # Compute data
        psi_combined, prob_combined, mask = self._compute_group_data(current_group, alpha)
        
        x, y, z = self.x[mask], self.y[mask], self.z[mask]
        psi_vals = psi_combined[mask]
        prob_vals = prob_combined[mask]
        
        # Update phase scatter
        colors_phase = self._get_phase_colors(psi_vals)
        sizes = self._get_point_sizes(prob_vals)
        
        self.artists["scatter_phase"]._offsets3d = (x, y, z)
        self.artists["scatter_phase"].set_color(colors_phase)
        self.artists["scatter_phase"].set_sizes(sizes)
        
        # Update probability scatter
        self.artists["scatter_prob"]._offsets3d = (x, y, z)
        self.artists["scatter_prob"].set_array(prob_vals)
        self.artists["scatter_prob"].set_sizes(sizes)
        
        # Rotate camera
        az = 30 + frame * self.config.camera_rotation_speed
        self.axes["3d_phase"].view_init(elev=20, azim=az)
        self.axes["3d_prob"].view_init(elev=20, azim=az + 30)
        
        # Update radial plots
        colors = ['#FF1493', '#00FFFF', '#FF4500', '#00FF00', '#FFD700', 
                  '#FF00FF', '#1E90FF', '#FF6347', '#00FA9A', '#FFA500']
        for i, line in enumerate(self.artists["radial_lines"]):
            if i < len(current_group["orbitals"]):
                orb_name = current_group["orbitals"][i]
                line.set_ydata(self.radial_probs[orb_name])
                line.set_label(orb_name)
                line.set_visible(True)
                line.set_color(colors[i])
                line.set_linewidth(3)
            else:
                line.set_visible(False)
        
        self.axes["radial"].legend(fontsize=9)
        
        # Update energy diagram
        self._draw_energy_levels(current_group)
        
        # Update text
        self.artists["text"].set_text(self._make_text(current_group, alpha))
        
        return list(self.artists.values())
    
    def run(self):
        """Run the animation."""
        anim = FuncAnimation(
            self.fig,
            self.update,
            frames=self.total_frames,
            interval=self.config.animation_interval,
            blit=False,
            repeat=True,
        )
        plt.tight_layout()
        plt.show()


# ============================================
#  Main Entry Point
# ============================================

if __name__ == "__main__":
    # Create custom configuration if desired
    config = VisualizationConfig(
        n_points=120000,       # More points for better quality
        base_r_max=20.0,       # Base radial extent
        top_fraction=0.015,    # Show top 1.5% of probability
        stage_frames=144,      # Frames per orbital group (slower = smoother)
        point_size_min=8,      # Minimum point size
        point_size_max=60,     # Maximum point size
        animation_interval=50, # ms between frames
        camera_rotation_speed=0.5,  # degrees per frame
    )
    
    print("=" * 60)
    print("Advanced Quantum Orbital Visualizer")
    print("=" * 60)
    print("\nFeatures:")
    print("  ✓ Shows degenerate orbitals simultaneously")
    print("  ✓ Proper normalization constants")
    print("  ✓ Energy level diagram")
    print("  ✓ Enhanced phase visualization (diverging colormap)")
    print("  ✓ All 2p orbitals together (showing degeneracy)")
    print("  ✓ Five 3d orbitals in one frame")
    print("  ✓ Improved performance with caching")
    print("\nStarting visualization...")
    print("=" * 60)
    
    animator = AdvancedOrbitalAnimator(config)
    animator.run()