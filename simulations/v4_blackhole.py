import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# BLACK HOLE V4
#
# Schwarzschild black-hole shadow + gravitational lensing
#
# Units:
#     G = c = M = 1
#
# Schwarzschild radius:
#     rs = 2M
#
# Photon sphere:
#     r_ph = 3M
#
# Critical impact parameter:
#     b_crit = 3 sqrt(3) M
# ============================================================

M = 1.0

rs = 2.0 * M
photon_sphere = 3.0 * M
b_critical = 3.0 * np.sqrt(3.0) * M

print("Black hole parameters")
print("---------------------")
print(f"Mass M              = {M}")
print(f"Schwarzschild radius = {rs:.4f}")
print(f"Photon sphere        = {photon_sphere:.4f}")
print(f"Critical impact b    = {b_critical:.4f}")


# ============================================================
# CAMERA
# ============================================================

# Distance between observer and black hole

observer_distance = 25.0

# Image resolution

WIDTH = 700
HEIGHT = 700

# Field of view

FOV = 12.0

# Pixel coordinates

x = np.linspace(
    -FOV / 2,
    FOV / 2,
    WIDTH
)

y = np.linspace(
    -FOV / 2,
    FOV / 2,
    HEIGHT
)

X, Y = np.meshgrid(x, y)

# Impact parameter of each ray

b = np.sqrt(X**2 + Y**2)


# ============================================================
# BACKGROUND STAR FIELD
# ============================================================

rng = np.random.default_rng(1234)

# Create random stars in angular coordinates

STAR_COUNT = 1200

star_theta = rng.uniform(
    0,
    2 * np.pi,
    STAR_COUNT
)

star_phi = rng.uniform(
    -np.pi / 2,
    np.pi / 2,
    STAR_COUNT
)

star_brightness = rng.uniform(
    0.4,
    1.0,
    STAR_COUNT
)

star_size = rng.uniform(
    0.4,
    1.5,
    STAR_COUNT
)


# ============================================================
# CREATE BACKGROUND IMAGE
# ============================================================

background = np.zeros(
    (HEIGHT, WIDTH, 3)
)

# Very faint background

background[:, :, :] = 0.002


# ============================================================
# PUT STARS ON THE BACKGROUND
# ============================================================

for i in range(STAR_COUNT):

    # Convert angular position to image position

    sx = (
        star_theta[i] / (2 * np.pi)
        * WIDTH
    )

    sy = (
        (star_phi[i] + np.pi / 2)
        / np.pi
        * HEIGHT
    )

    ix = int(sx) % WIDTH
    iy = int(sy) % HEIGHT

    radius = int(
        max(1, star_size[i])
    )

    brightness = star_brightness[i]

    for dx in range(
        -radius,
        radius + 1
    ):

        for dy in range(
            -radius,
            radius + 1
        ):

            px = (ix + dx) % WIDTH
            py = iy + dy

            if (
                0 <= py < HEIGHT
                and dx * dx + dy * dy <= radius * radius
            ):

                background[
                    py,
                    px,
                    :
                ] = brightness


# ============================================================
# GRAVITATIONAL LENSING
# ============================================================
#
# For a Schwarzschild black hole, we numerically integrate
# the photon orbit equation:
#
#       d²u
#       ---- + u = 3Mu²
#       dφ²
#
# where:
#
#       u = 1/r
#
# We calculate a deflection angle for each impact parameter.
# ============================================================


def calculate_deflection(b_value):

    """
    Calculate the gravitational deflection angle
    for a photon with impact parameter b.

    Returns:
        deflection angle
        or NaN if photon is captured.
    """

    b_abs = abs(b_value)

    # Photons below critical impact parameter
    # fall into the black hole.

    if b_abs <= b_critical:

        return np.nan

    # --------------------------------------------------------
    # Start very far away
    # --------------------------------------------------------

    R = observer_distance

    u = 1.0 / R

    # Initial derivative.
    #
    # For a photon arriving from infinity:
    #
    # du/dφ ≈ +1/b
    #

    du = 1.0 / b_abs

    phi = 0.0

    # --------------------------------------------------------
    # Integrate until photon is moving back toward infinity.
    # --------------------------------------------------------

    step = 0.002

    maximum_steps = 30000

    previous_u = u

    for _ in range(maximum_steps):

        # RK4

        def f(u, du):

            return du, 3.0 * M * u * u - u

        k1u, k1du = f(u, du)

        k2u, k2du = f(
            u + 0.5 * step * k1u,
            du + 0.5 * step * k1du
        )

        k3u, k3du = f(
            u + 0.5 * step * k2u,
            du + 0.5 * step * k2du
        )

        k4u, k4du = f(
            u + step * k3u,
            du + step * k3du
        )

        u += (
            step / 6.0
        ) * (
            k1u
            + 2.0 * k2u
            + 2.0 * k3u
            + k4u
        )

        du += (
            step / 6.0
        ) * (
            k1du
            + 2.0 * k2du
            + 2.0 * k3du
            + k4du
        )

        phi += step

        if not np.isfinite(u):

            return np.nan

        if u <= 0:

            break

        r = 1.0 / u

        # Photon has returned to large distance

        if (
            r >= R
            and phi > np.pi / 2
        ):

            break

        # Safety condition

        if r <= rs:

            return np.nan

    # --------------------------------------------------------
    # For a straight-line trajectory the total angle is π.
    #
    # The deviation from π gives the deflection.
    # --------------------------------------------------------

    deflection = phi - np.pi

    return deflection


# ============================================================
# CALCULATE DEFLECTION CURVE
# ============================================================

print()
print("Calculating photon deflection...")

b_values = np.linspace(
    b_critical * 1.0005,
    FOV / 2,
    500
)

deflections = np.zeros_like(
    b_values
)

for i, b_value in enumerate(b_values):

    deflections[i] = calculate_deflection(
        b_value
    )

print("Done.")


# ============================================================
# INTERPOLATION FUNCTION
# ============================================================

valid = np.isfinite(
    deflections
)


def lens_angle(b_value):

    """
    Interpolate the numerically calculated
    Schwarzschild deflection.
    """

    sign = np.sign(b_value)

    value = np.abs(b_value)

    result = np.interp(
        value,
        b_values[valid],
        deflections[valid]
    )

    return sign * result


# ============================================================
# CREATE LENSED IMAGE
# ============================================================

print("Rendering gravitational lens...")

lensed_image = np.zeros_like(
    background
)

# Angular coordinate of every image pixel

image_angle = np.arctan2(
    Y,
    X
)

# ------------------------------------------------------------
# Rays inside the critical impact parameter
# ------------------------------------------------------------

shadow = (
    b <= b_critical
)

# ------------------------------------------------------------
# Rays outside the shadow
# ------------------------------------------------------------

outside = ~shadow

# Calculate gravitational deflection

deflection = np.zeros_like(b)

# Only calculate for outside pixels

deflection[outside] = np.vectorize(
    lens_angle
)(b[outside])

# ------------------------------------------------------------
# Map source coordinates
# ------------------------------------------------------------

# The black hole bends the apparent position
# of background objects.

source_angle = (
    image_angle
    + deflection
)

# Normalize angle

source_angle = (
    source_angle + np.pi
) % (2 * np.pi) - np.pi

# Convert source angle to horizontal
# background coordinate

source_x = (
    (
        source_angle + np.pi
    )
    / (2 * np.pi)
    * (WIDTH - 1)
).astype(int)

source_x = np.clip(
    source_x,
    0,
    WIDTH - 1
)

# Vertical coordinate remains approximately
# the same in this 2D visualization.

source_y = (
    (
        Y / FOV + 0.5
    )
    * (HEIGHT - 1)
).astype(int)

source_y = np.clip(
    source_y,
    0,
    HEIGHT - 1
)

# ------------------------------------------------------------
# Sample background
# ------------------------------------------------------------

for channel in range(3):

    channel_data = background[
        source_y,
        source_x,
        channel
    ]

    lensed_image[:, :, channel] = channel_data


# ============================================================
# BLACK HOLE SHADOW
# ============================================================

lensed_image[shadow] = 0.0


# ============================================================
# ADD PHOTON RING GLOW
# ============================================================

ring_width = 0.045

ring = np.exp(
    -(
        (b - b_critical)
        / ring_width
    )**2
)

# Strong but thin ring

for channel in range(3):

    lensed_image[:, :, channel] += (
        ring * 0.7
    )


# ============================================================
# NORMALIZE
# ============================================================

lensed_image = np.clip(
    lensed_image,
    0,
    1
)


# ============================================================
# DISPLAY
# ============================================================

fig, ax = plt.subplots(
    figsize=(9, 9)
)

fig.patch.set_facecolor(
    "black"
)

ax.set_facecolor(
    "black"
)

ax.imshow(
    lensed_image,
    origin="lower",
    extent=[
        -FOV / 2,
        FOV / 2,
        -FOV / 2,
        FOV / 2
    ]
)

ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Schwarzschild Black Hole — Gravitational Lensing",
    color="white",
    fontsize=14
)

plt.tight_layout()

plt.show()