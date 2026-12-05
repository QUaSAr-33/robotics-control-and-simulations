import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --------------------------------------------------
# Mini Black Hole - Version 1
# Newtonian gravity simulation
# --------------------------------------------------

G = 1.0
M = 1.0

dt = 0.015
frames = 1000

# Schwarzschild radius in our dimensionless units
rs = 2 * G * M

# Number of particles
n = 80

rng = np.random.default_rng(7)

# --------------------------------------------------
# Initial particle positions
# --------------------------------------------------

r = rng.uniform(5, 14, n)
theta = rng.uniform(0, 2 * np.pi, n)

x = r * np.cos(theta)
y = r * np.sin(theta)

# --------------------------------------------------
# Initial velocities
# --------------------------------------------------

# Circular orbit velocity:
#
#        GM
# v = sqrt(---)
#         r
#
v = np.sqrt(G * M / r)

# Slightly vary the velocities so particles
# don't all behave identically.
v *= rng.uniform(0.82, 1.08, n)

vx = -v * np.sin(theta)
vy =  v * np.cos(theta)

# --------------------------------------------------
# Create figure
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(8, 8))

fig.patch.set_facecolor("black")
ax.set_facecolor("black")

ax.set_xlim(-16, 16)
ax.set_ylim(-16, 16)

ax.set_aspect("equal")

ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Mini Black Hole — Newtonian Simulation",
    color="white",
    fontsize=14
)

# --------------------------------------------------
# Event horizon
# --------------------------------------------------

event_horizon = plt.Circle(
    (0, 0),
    rs,
    color="black",
    edgecolor="white",
    linewidth=1.5
)

ax.add_patch(event_horizon)

# --------------------------------------------------
# Gravitational field guide rings
# --------------------------------------------------

for radius in [3, 5, 8, 11, 14]:

    ring = plt.Circle(
        (0, 0),
        radius,
        fill=False,
        edgecolor="gray",
        linewidth=0.4,
        alpha=0.2
    )

    ax.add_patch(ring)

# --------------------------------------------------
# Particle plot
# --------------------------------------------------

particles = ax.scatter(
    x,
    y,
    s=12,
    c=r,
    cmap="plasma",
    vmin=rs,
    vmax=16
)

# --------------------------------------------------
# Animation update
# --------------------------------------------------

def update(frame):

    global x, y, vx, vy

    # Distance from black hole
    r = np.sqrt(x**2 + y**2)

    # Prevent division by zero
    safe_r = np.maximum(r, 0.3)

    # Newtonian gravitational acceleration
    #
    #          GM
    # a = - -------- r_hat
    #          r²
    #
    ax_gravity = -G * M * x / safe_r**3
    ay_gravity = -G * M * y / safe_r**3

    # Update velocity
    vx += ax_gravity * dt
    vy += ay_gravity * dt

    # Update position
    x += vx * dt
    y += vy * dt

    # Calculate new distance
    r = np.sqrt(x**2 + y**2)

    # --------------------------------------------------
    # Particles entering the event horizon
    # --------------------------------------------------

    captured = r < rs

    if np.any(captured):

        count = np.sum(captured)

        # Respawn particles farther away.
        #
        # This is only for visualization so the
        # simulation doesn't eventually become empty.

        new_r = rng.uniform(10, 15, count)

        new_theta = rng.uniform(
            0,
            2 * np.pi,
            count
        )

        x[captured] = new_r * np.cos(new_theta)
        y[captured] = new_r * np.sin(new_theta)

        new_v = np.sqrt(G * M / new_r)

        new_v *= rng.uniform(
            0.82,
            1.08,
            count
        )

        vx[captured] = -new_v * np.sin(new_theta)
        vy[captured] =  new_v * np.cos(new_theta)

    # Update particle positions
    particles.set_offsets(
        np.column_stack((x, y))
    )

    # Update particle colors
    particles.set_array(
        np.sqrt(x**2 + y**2)
    )

    return particles,


# --------------------------------------------------
# Start animation
# --------------------------------------------------

animation = FuncAnimation(
    fig,
    update,
    frames=frames,
    interval=20,
    blit=True
)

# Open actual GUI window
plt.show()