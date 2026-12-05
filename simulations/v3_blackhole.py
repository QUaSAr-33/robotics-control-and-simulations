import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ============================================================
# BLACK HOLE V3
# Schwarzschild photon trajectories
#
# Units:
# G = c = M = 1
#
# Schwarzschild radius:
# rs = 2M = 2
# ============================================================

M = 1.0
rs = 2.0

# Simulation size
R_START = 18.0

# Number of photons
N = 45

# Integration step
dt = 0.002

# Number of integration steps
STEPS = 4500

# Impact parameters
impact_parameters = np.linspace(-7.0, 7.0, N)


# ============================================================
# SCHWARZSCHILD GEODESIC
#
# u = 1/r
#
# d²u/dφ² + u = 3Mu²
#
# Therefore:
#
# u'' = 3Mu² - u
# ============================================================

def derivatives(u, du):
    """
    Returns:
        du/dφ
        d²u/dφ²
    """

    return du, 3.0 * M * u * u - u


# ============================================================
# RK4 INTEGRATION
# ============================================================

def rk4_step(u, du, h):

    k1_u, k1_du = derivatives(u, du)

    k2_u, k2_du = derivatives(
        u + 0.5 * h * k1_u,
        du + 0.5 * h * k1_du
    )

    k3_u, k3_du = derivatives(
        u + 0.5 * h * k2_u,
        du + 0.5 * h * k2_du
    )

    k4_u, k4_du = derivatives(
        u + h * k3_u,
        du + h * k3_du
    )

    new_u = u + (
        h / 6.0
    ) * (
        k1_u
        + 2.0 * k2_u
        + 2.0 * k3_u
        + k4_u
    )

    new_du = du + (
        h / 6.0
    ) * (
        k1_du
        + 2.0 * k2_du
        + 2.0 * k3_du
        + k4_du
    )

    return new_u, new_du


# ============================================================
# CREATE PHOTON TRAJECTORIES
# ============================================================

trajectories = []

for b in impact_parameters:

    # --------------------------------------------------------
    # Start photon far from black hole
    # --------------------------------------------------------

    x = -R_START
    y = b

    # Initial radius
    r = np.sqrt(x*x + y*y)

    # Initial polar angle
    phi = np.arctan2(y, x)

    # --------------------------------------------------------
    # Initial u
    # --------------------------------------------------------

    u = 1.0 / r

    # --------------------------------------------------------
    # Approximate initial derivative
    #
    # From the Schwarzschild null geodesic equation:
    #
    # (du/dφ)^2 =
    #
    # 1/b² - u² + 2Mu³
    # --------------------------------------------------------

    if abs(b) < 1e-8:

        du = 0.0

    else:

        value = (
            1.0 / (b*b)
            - u*u
            + 2.0 * M * u*u*u
        )

        value = max(value, 0.0)

        # Photon is initially moving toward the black hole
        du = -np.sqrt(value)

    # --------------------------------------------------------
    # Store trajectory
    # --------------------------------------------------------

    trajectory = []

    # --------------------------------------------------------
    # Integrate
    # --------------------------------------------------------

    for step in range(STEPS):

        # Prevent numerical explosion
        if not np.isfinite(u):

            break

        # Radius
        if u <= 0:

            break

        r = 1.0 / u

        # ----------------------------------------------------
        # Event horizon
        # ----------------------------------------------------

        if r <= rs:

            break

        # ----------------------------------------------------
        # Stop very far away
        # ----------------------------------------------------

        if r > 25.0 and step > 100:

            break

        # ----------------------------------------------------
        # Convert polar coordinates -> Cartesian
        # ----------------------------------------------------

        px = r * np.cos(phi)
        py = r * np.sin(phi)

        trajectory.append((px, py))

        # ----------------------------------------------------
        # Integrate geodesic
        # ----------------------------------------------------

        u, du = rk4_step(
            u,
            du,
            dt
        )

        phi += dt

    trajectories.append(
        np.array(trajectory)
    )


# ============================================================
# FIGURE
# ============================================================

fig, ax = plt.subplots(
    figsize=(9, 9)
)

fig.patch.set_facecolor("black")
ax.set_facecolor("black")

ax.set_xlim(
    -R_START,
    R_START
)

ax.set_ylim(
    -R_START,
    R_START
)

ax.set_aspect("equal")

ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Black Hole — Schwarzschild Photon Geodesics",
    color="white",
    fontsize=15
)


# ============================================================
# EVENT HORIZON
# ============================================================

event_horizon = plt.Circle(
    (0, 0),
    rs,
    facecolor="black",
    edgecolor="white",
    linewidth=1.5,
    zorder=20
)

ax.add_patch(event_horizon)


# ============================================================
# PHOTON SPHERE
#
# r = 3M
# ============================================================

photon_sphere = plt.Circle(
    (0, 0),
    3.0 * M,
    fill=False,
    edgecolor="orange",
    linewidth=0.8,
    linestyle="--",
    alpha=0.5
)

ax.add_patch(photon_sphere)


# ============================================================
# TRAJECTORY LINES
# ============================================================

lines = []

for trajectory in trajectories:

    line, = ax.plot(
        [],
        [],
        linewidth=0.8,
        alpha=0.8
    )

    lines.append(line)


# ============================================================
# ANIMATION
# ============================================================

max_length = max(
    len(t)
    for t in trajectories
)


def update(frame):

    for i, trajectory in enumerate(trajectories):

        length = min(
            frame,
            len(trajectory)
        )

        if length > 1:

            lines[i].set_data(
                trajectory[:length, 0],
                trajectory[:length, 1]
            )

    return lines


animation = FuncAnimation(
    fig,
    update,
    frames=max_length,
    interval=20,
    blit=True
)


# ============================================================
# SHOW
# ============================================================

plt.show()