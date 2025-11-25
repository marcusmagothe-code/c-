"""
Quantum-style Carbon Atom (Electrons as Moving Dots)
---------------------------------------------------
Goal: Intuitive picture that kills Bohr's circular orbits mentally and
replaces them with fuzzy, orbital-shaped regions where electrons roam.

We represent:
  - Nucleus at origin.
  - 6 electrons:
      2 in 1s
      2 in 2s
      2 in 2p (rough p-like motion)

Each electron:
  - Randomly chooses target positions consistent with its orbital type.
  - Moves smoothly between those targets, creating non-circular,
    "fuzzy" paths over time.

This is NOT exact QM, just good intuition.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401


# -------------------- utilities --------------------

def set_axes_equal(ax):
    """Make 3D axes use same scale on x,y,z."""
    limits = np.array([
        ax.get_xlim3d(),
        ax.get_ylim3d(),
        ax.get_zlim3d()
    ])
    span = limits[:, 1] - limits[:, 0]
    centers = np.mean(limits, axis=1)
    r = 0.5 * max(span)
    ax.set_xlim3d([centers[0] - r, centers[0] + r])
    ax.set_ylim3d([centers[1] - r, centers[1] + r])
    ax.set_zlim3d([centers[2] - r, centers[2] + r])


def sph2cart(r, theta, phi):
    """Spherical -> Cartesian."""
    x = r * np.sin(theta) * np.cos(phi)
    y = r * np.sin(theta) * np.sin(phi)
    z = r * np.cos(theta)
    return np.stack([x, y, z], axis=-1)


# -------------------- "orbital" samplers --------------------
# These are *intuitive* samplers, not exact hydrogen math.

def sample_1s(n=1):
    """
    Sample positions for 1s electrons:
    - Prefer small r (near nucleus).
    - Isotropic (any direction).
    """
    # radial ~ exponential-ish
    r = np.random.exponential(scale=0.6, size=n)  # shorter distances
    # angles uniform
    theta = np.arccos(2 * np.random.rand(n) - 1)
    phi = 2 * np.pi * np.random.rand(n)
    return sph2cart(r, theta, phi)


def sample_2s(n=1):
    """
    Sample positions for 2s electrons:
    - Further out than 1s.
    - Some variability (like a shell, but fuzzy).
    """
    # slightly larger scale
    base = np.random.exponential(scale=1.2, size=n)
    # add some spread, mild node-ish dip near center
    r = base + 0.4 * np.random.randn(n)
    r = np.clip(np.abs(r), 0.4, 3.0)

    theta = np.arccos(2 * np.random.rand(n) - 1)
    phi = 2 * np.pi * np.random.rand(n)
    return sph2cart(r, theta, phi)


def sample_2p_axis(axis="z", n=1):
    """
    Sample positions for 2p-like electrons:
    - Dumbbell-ish distribution along chosen axis (x, y, or z).
    - Probability higher in lobes, suppressed near nodal plane.
    """
    # radial shell-ish
    r = np.random.normal(loc=2.0, scale=0.3, size=n)
    r = np.clip(np.abs(r), 1.0, 3.0)

    # angle biased to align with chosen axis direction
    # e.g. for p_z, prefer cos(theta)^2 large
    # We'll rejection-sample to bias angles.
    pts = []
    while len(pts) < n:
        # sample uniform angles
        t = np.arccos(2 * np.random.rand() - 1)
        p = 2 * np.pi * np.random.rand()
        # direction unit vector
        x = np.sin(t) * np.cos(p)
        y = np.sin(t) * np.sin(p)
        z = np.cos(t)

        if axis == "z":
            weight = z ** 2
        elif axis == "x":
            weight = x ** 2
        else:
            weight = y ** 2

        # accept with probability ~ weight (more in lobes)
        if np.random.rand() < weight:
            pts.append((t, p))

    theta = np.array([pt[0] for pt in pts])
    phi = np.array([pt[1] for pt in pts])
    return sph2cart(r, theta, phi)


# -------------------- main visualization --------------------

def main():
    print("Starting quantum-style carbon visualization...")

    # 6 electrons: assign orbitals
    # indices: 0,1 -> 1s ; 2,3 -> 2s ; 4 -> 2p_z ; 5 -> 2p_x
    n_electrons = 6
    kinds = ["1s", "1s", "2s", "2s", "2p_z", "2p_x"]
    colors = ["cyan", "cyan", "lime", "lime", "orange", "magenta"]

    # initial positions and targets
    positions = np.zeros((n_electrons, 3))
    targets = np.zeros_like(positions)

    def resample_target(i):
        """Pick a new target position for electron i based on its orbital kind."""
        kind = kinds[i]
        if kind == "1s":
            return sample_1s(1)[0]
        elif kind == "2s":
            return sample_2s(1)[0]
        elif kind == "2p_z":
            return sample_2p_axis("z", 1)[0]
        elif kind == "2p_x":
            return sample_2p_axis("x", 1)[0]
        else:
            return sample_2s(1)[0]

    # sample initial targets and start electrons near there
    for i in range(n_electrons):
        tgt = resample_target(i)
        targets[i] = tgt
        positions[i] = tgt + 0.1 * np.random.randn(3)

    # figure + axis
    fig = plt.figure(figsize=(7, 7))
    ax = fig.add_subplot(111, projection="3d", facecolor="black")
    ax.axis("off")

    # nucleus
    ax.scatter(0, 0, 0, c="gold", s=200)

    sc = ax.scatter(
        positions[:, 0],
        positions[:, 1],
        positions[:, 2],
        c=colors,
        s=40,
    )

    ax.set_title(
        "Carbon: electrons as moving dots\n"
        "No Bohr circles – fuzzy orbital regions",
        color="white"
    )
    # set a fixed cube around origin
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-3.5, 3.5)
    ax.set_zlim(-3.5, 3.5)
    set_axes_equal(ax)

    # movement parameters
    alpha = 0.07  # how fast electrons move toward their target
    jitter_scale = 0.03  # small randomness on top
    steps_to_new_target = 80
    step_counter = 0

    def update(frame):
        nonlocal positions, targets, step_counter

        step_counter += 1
        # occasionally choose new random target positions
        if step_counter % steps_to_new_target == 0:
            for i in range(n_electrons):
                targets[i] = resample_target(i)

        # move each electron slightly toward its target + jitter
        direction = targets - positions
        positions += alpha * direction + jitter_scale * np.random.randn(*positions.shape)

        # update scatter
        sc._offsets3d = (
            positions[:, 0],
            positions[:, 1],
            positions[:, 2],
        )

        # rotate the viewpoint slowly
        ax.view_init(elev=30, azim=frame * 0.7)

        return sc,

    anim = FuncAnimation(
        fig, update,
        frames=600,
        interval=40,
        blit=False,
        repeat=True
    )

    plt.show()


if __name__ == "__main__":
    main()
