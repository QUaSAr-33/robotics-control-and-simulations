import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ============================================================
# MINI BLACK HOLE — VERSION 2
# Black hole + accretion disk
# ============================================================

G = 1.0
M = 1.0

dt = 0.008
frames = 2000

# Schwarzschild radius in our dimensionless system
rs = 2 * G * M

rng = np.random.default_rng(42)

# ============================================================
# PARTICLES
# ============================================================

N = 500

# Start particles between these radii
r = rng.uniform(3.0, 14.0, N)

theta = rng.uniform(0, 2 * np.pi, N)

# Position
x = r * np.cos(theta)
y = r * np.sin(theta)

# ============================================================
# VELOCITY
# ============================================================

# Circular orbital velocity
v_orbit = np.sqrt(G * M / r)

# Slight variation between particles
v_orbit *= rng.uniform(0.92, 1.04, N)

# Tangential velocity
vx = -v_orbit * np.sin(theta)
vy =  v_orbit * np.cos(theta)

# Small inward radial velocity
inward_speed = rng.uniform(0.01, 0.05, N)

vx += -inward_speed * np.cos(theta)
vy += -inward_speed * np.sin(theta)

# ============================================================
# FIGURE
# ============================================================

fig, ax = plt.subplots(figsize=(9, 9))

fig.patch.set_facecolor("black")
ax.set_facecolor("black")

ax.set_xlim(-16, 16)
ax.set_ylim(-16, 16)

ax.set_aspect("equal")

ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Mini Black Hole — Accretion Disk",
    color="white",
    fontsize=15
)

# ============================================================
# EVENT HORIZON
# ============================================================

event_horizon = plt.Circle(
    (0, 0),
    rs,
    color="black",
    edgecolor="white",
    linewidth=1.5,
    zorder=10
)

ax.add_patch(event_horizon)

# ============================================================
# INNER GLOW
# ============================================================

# Draw several translucent rings to give the central region
# a little visual depth.

for radius in np.linspace(rs, 3.5, 12):

    alpha = 0.04

    glow = plt.Circle(
        (0, 0),
        radius,
        color="orange",
        alpha=alpha,
        zorder=2
    )

    ax.add_patch(glow)

# ============================================================
# ACCRETION DISK GUIDE
# ============================================================

# Thin rings showing the disk structure

for radius in [4, 6, 8, 10, 12, 14]:

    ring = plt.Circle(
        (0, 0),
        radius,
        fill=False,
        edgecolor="orange",
        linewidth=0.3,
        alpha=0.08
    )

    ax.add_patch(ring)

# ============================================================
# PARTICLES
# ============================================================

particles = ax.scatter(
    x,
    y,
    s=5,
    c=r,
    cmap="inferno",
    vmin=rs,
    vmax=14,
    alpha=0.85,
    edgecolors="none"
)

# ============================================================
# CENTRAL BLACK HOLE
# ============================================================

black_hole = plt.Circle(
    (0, 0),
    rs,
    color="black",
    zorder=9
)

ax.add_patch(black_hole)

# ============================================================
# UPDATE FUNCTION
# ============================================================

def update(frame):

    global x, y, vx, vy

    # --------------------------------------------------------
    # Distance from black hole
    # --------------------------------------------------------

    r = np.sqrt(x**2 + y**2)

    safe_r = np.maximum(r, 0.25)

    # --------------------------------------------------------
    # Newtonian gravity
    # --------------------------------------------------------

    ax_gravity = -G * M * x / safe_r**3
    ay_gravity = -G * M * y / safe_r**3

    # --------------------------------------------------------
    # Update velocity
    # --------------------------------------------------------

    vx += ax_gravity * dt
    vy += ay_gravity * dt

    # --------------------------------------------------------
    # Artificial accretion
    #
    # This slowly removes orbital energy, causing particles
    # to spiral inward.
    # --------------------------------------------------------

    drag = 0.0008

    vx *= (1 - drag)
    vy *= (1 - drag)

    # --------------------------------------------------------
    # Update position
    # --------------------------------------------------------

    x += vx * dt
    y += vy * dt

    # --------------------------------------------------------
    # New radius
    # --------------------------------------------------------

    r = np.sqrt(x**2 + y**2)

    # ========================================================
    # PARTICLES THAT FALL INTO THE BLACK HOLE
    # ========================================================

    captured = r < rs

    if np.any(captured):

        count = np.sum(captured)

        # Respawn them at the outer edge of the disk.
        #
        # This is purely for visualization.

        new_r = rng.uniform(10, 14, count)

        new_theta = rng.uniform(
            0,
            2 * np.pi,
            count
        )

        x[captured] = (
            new_r * np.cos(new_theta)
        )

        y[captured] = (
            new_r * np.sin(new_theta)
        )

        # New orbital velocity

        new_v = np.sqrt(G * M / new_r)

        new_v *= rng.uniform(
            0.92,
            1.04,
            count
        )

        vx[captured] = (
            -new_v * np.sin(new_theta)
        )

        vy[captured] = (
             new_v * np.cos(new_theta)
        )

        # Small inward velocity

        inward = rng.uniform(
            0.01,
            0.05,
            count
        )

        vx[captured] += (
            -inward * np.cos(new_theta)
        )

        vy[captured] += (
            -inward * np.sin(new_theta)
        )

    # ========================================================
    # UPDATE PARTICLES
    # ========================================================

    particles.set_offsets(
        np.column_stack((x, y))
    )

    # Color based on distance
    particles.set_array(
        np.sqrt(x**2 + y**2)
    )

    return particles,


# ============================================================
# ANIMATION
# ============================================================

animation = FuncAnimation(
    fig,
    update,
    frames=frames,
    interval=15,
    blit=True
)

plt.show()