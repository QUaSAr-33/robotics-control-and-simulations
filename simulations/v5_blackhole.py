import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# BLACK HOLE V5
#
# Relativistic ray-traced Schwarzschild black hole
#
# Units:
#       G = c = M = 1
#
# Schwarzschild radius:
#       rs = 2M
#
# Photon sphere:
#       r_ph = 3M
#
# Critical impact parameter:
#       b_crit = 3sqrt(3)M
# ============================================================


# ============================================================
# PHYSICAL PARAMETERS
# ============================================================

M = 1.0

rs = 2.0 * M
r_ph = 3.0 * M

b_critical = 3.0 * np.sqrt(3.0) * M


# ============================================================
# CAMERA
# ============================================================

WIDTH = 700
HEIGHT = 700

CAMERA_DISTANCE = 30.0

FOV = 14.0


# ============================================================
# ACCRETION DISK
# ============================================================

DISK_INNER = 3.2 * M
DISK_OUTER = 11.0 * M


# ============================================================
# IMAGE COORDINATES
# ============================================================

screen_x = np.linspace(
    -FOV / 2,
    FOV / 2,
    WIDTH
)

screen_y = np.linspace(
    -FOV / 2,
    FOV / 2,
    HEIGHT
)

X, Y = np.meshgrid(
    screen_x,
    screen_y
)


# ============================================================
# IMPACT PARAMETER
#
# Because Schwarzschild spacetime is spherically symmetric,
# every photon trajectory can be reduced to a 2D plane.
#
# b is the photon's impact parameter.
# ============================================================

B = np.sqrt(
    X**2 + Y**2
)


# ============================================================
# STAR BACKGROUND
# ============================================================

rng = np.random.default_rng(12345)

STAR_COUNT = 1800

stars_x = rng.uniform(
    -FOV / 2,
    FOV / 2,
    STAR_COUNT
)

stars_y = rng.uniform(
    -FOV / 2,
    FOV / 2,
    STAR_COUNT
)

stars_brightness = rng.uniform(
    0.25,
    1.0,
    STAR_COUNT
)

stars_size = rng.uniform(
    0.3,
    1.3,
    STAR_COUNT
)


# ============================================================
# CREATE BACKGROUND
# ============================================================

image = np.zeros(
    (HEIGHT, WIDTH, 3),
    dtype=np.float64
)

# Very faint space background

image[:, :, :] = 0.002


# ============================================================
# DRAW STARS
# ============================================================

for sx, sy, brightness, size in zip(
    stars_x,
    stars_y,
    stars_brightness,
    stars_size
):

    px = int(
        (sx + FOV / 2)
        / FOV
        * WIDTH
    )

    py = int(
        (sy + FOV / 2)
        / FOV
        * HEIGHT
    )

    if (
        px < 0
        or px >= WIDTH
        or py < 0
        or py >= HEIGHT
    ):
        continue

    radius = max(
        1,
        int(size)
    )

    for dx in range(
        -radius,
        radius + 1
    ):

        for dy in range(
            -radius,
            radius + 1
        ):

            xx = px + dx
            yy = py + dy

            if (
                0 <= xx < WIDTH
                and 0 <= yy < HEIGHT
            ):

                distance = np.sqrt(
                    dx * dx + dy * dy
                )

                if distance <= radius:

                    value = (
                        brightness
                        * np.exp(
                            -distance**2
                        )
                    )

                    image[
                        yy,
                        xx,
                        0
                    ] += value

                    image[
                        yy,
                        xx,
                        1
                    ] += value

                    image[
                        yy,
                        xx,
                        2
                    ] += value


# ============================================================
# DEFLECTION ANGLE
#
# We use the Schwarzschild null-geodesic equation:
#
#       u'' + u = 3Mu²
#
# with:
#
#       u = 1/r
#
# Instead of integrating every image pixel independently,
# we calculate a lookup table of deflection angles.
# ============================================================


def calculate_deflection(b):

    """
    Numerically calculate the total deflection
    angle for a photon with impact parameter b.
    """

    b = float(abs(b))

    # Photons below the critical impact parameter
    # are captured by the black hole.

    if b <= b_critical:

        return np.nan

    # --------------------------------------------------------
    # Initial conditions
    # --------------------------------------------------------

    r0 = CAMERA_DISTANCE

    u = 1.0 / r0

    # From the null geodesic equation:
    #
    # (du/dphi)^2 =
    #
    # 1/b² - u² + 2Mu³

    value = (
        1.0 / b**2
        - u**2
        + 2.0 * M * u**3
    )

    value = max(
        value,
        0.0
    )

    du = -np.sqrt(value)

    phi = 0.0

    step = 0.002

    maximum_steps = 50000

    # --------------------------------------------------------
    # RK4 integration
    # --------------------------------------------------------

    for _ in range(maximum_steps):

        if (
            not np.isfinite(u)
            or u <= 0
        ):
            break

        r = 1.0 / u

        # Photon has escaped again

        if (
            r >= r0
            and phi > 1.0
        ):
            break

        # Photon reaches horizon

        if r <= rs:

            return np.nan

        def f(u, du):

            return (
                du,
                3.0 * M * u**2 - u
            )

        k1u, k1v = f(
            u,
            du
        )

        k2u, k2v = f(
            u + 0.5 * step * k1u,
            du + 0.5 * step * k1v
        )

        k3u, k3v = f(
            u + 0.5 * step * k2u,
            du + 0.5 * step * k2v
        )

        k4u, k4v = f(
            u + step * k3u,
            du + step * k3v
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
            k1v
            + 2.0 * k2v
            + 2.0 * k3v
            + k4v
        )

        phi += step

    # --------------------------------------------------------
    # Deflection angle
    # --------------------------------------------------------

    return max(
        phi - np.pi,
        0.0
    )


# ============================================================
# CREATE DEFLECTION LOOKUP TABLE
# ============================================================

print()
print("==========================================")
print(" BLACK HOLE V5")
print("==========================================")
print()
print(
    f"Schwarzschild radius : {rs:.3f} M"
)

print(
    f"Photon sphere        : {r_ph:.3f} M"
)

print(
    f"Critical impact      : {b_critical:.3f} M"
)

print()
print("Calculating photon trajectories...")
print()


# Concentrate points near the photon sphere.
#
# This is important because the deflection changes
# extremely rapidly near b_critical.

b_table = np.concatenate([
    np.linspace(
        b_critical * 1.0001,
        b_critical * 1.05,
        500
    ),

    np.linspace(
        b_critical * 1.05,
        FOV / 2,
        500
    )
])

deflection_table = np.zeros_like(
    b_table
)


for i, b_value in enumerate(
    b_table
):

    deflection_table[i] = calculate_deflection(
        b_value
    )

    if i % 100 == 0:

        print(
            f"Progress: {100*i/len(b_table):5.1f}%"
        )


print()
print("Photon calculations complete.")
print()


# ============================================================
# INTERPOLATION
# ============================================================

valid = np.isfinite(
    deflection_table
)


deflection = np.zeros_like(
    B
)

outside = (
    B > b_critical
)

deflection[outside] = np.interp(
    B[outside],
    b_table[valid],
    deflection_table[valid]
)


# ============================================================
# BLACK HOLE SHADOW
# ============================================================

shadow = (
    B <= b_critical
)


# ============================================================
# ACCRETION DISK
#
# We construct the disk in the plane perpendicular
# to the camera.
#
# The disk has:
#
#   - temperature gradient
#   - brightness gradient
#   - inner edge
#   - relativistic-looking color shift
# ============================================================


disk_radius = B


disk = (
    (disk_radius >= DISK_INNER)
    &
    (disk_radius <= DISK_OUTER)
)


# Temperature falls with radius

temperature = np.zeros_like(
    B
)

temperature[disk] = (
    DISK_INNER
    / disk_radius[disk]
) ** 0.75


# Brightness

brightness = (
    temperature ** 4
)

brightness = np.clip(
    brightness,
    0,
    1
)


# ------------------------------------------------------------
# Add azimuthal variation.
#
# This imitates the fact that material orbiting the black
# hole moves toward the observer on one side and away
# from the observer on the other.
# ------------------------------------------------------------

angle = np.arctan2(
    Y,
    X
)

doppler = (
    1.0
    +
    0.75
    *
    np.sin(angle)
)

doppler = np.clip(
    doppler,
    0.25,
    2.0
)

brightness *= doppler**3


# ============================================================
# DISK COLOR
# ============================================================

disk_red = (
    brightness
)

disk_green = (
    brightness ** 1.8
)

disk_blue = (
    brightness ** 4
)


# ============================================================
# LENSING OF THE DISK
#
# The deflection angle is used to shift the apparent
# position of disk material.
# ============================================================

lens_strength = (
    deflection / np.pi
)

lens_strength = np.clip(
    lens_strength,
    0,
    3
)


# Create an apparent disk radius.

lensed_radius = (
    disk_radius
    *
    (
        1
        +
        0.55 * lens_strength
    )
)


# ============================================================
# CREATE FINAL IMAGE
# ============================================================

final = image.copy()


# ------------------------------------------------------------
# ACCRETION DISK
# ------------------------------------------------------------

disk_mask = (
    (lensed_radius >= DISK_INNER)
    &
    (lensed_radius <= DISK_OUTER)
    &
    (~shadow)
)


final[:, :, 0] += (
    disk_red
    * disk_mask
    * 1.5
)

final[:, :, 1] += (
    disk_green
    * disk_mask
    * 1.2
)

final[:, :, 2] += (
    disk_blue
    * disk_mask
    * 0.9
)


# ============================================================
# PHOTON RING
# ============================================================

ring_width = 0.045 * M

photon_ring = np.exp(
    -(
        (B - b_critical)
        / ring_width
    ) ** 2
)


# Strong narrow ring

final[:, :, 0] += (
    photon_ring
    * 1.4
)

final[:, :, 1] += (
    photon_ring
    * 0.65
)

final[:, :, 2] += (
    photon_ring
    * 0.12
)


# ============================================================
# EVENT HORIZON / SHADOW
# ============================================================

final[shadow] = 0.0


# ============================================================
# SLIGHT GRAVITATIONAL REDSHIFT
# ============================================================

redshift = np.ones_like(
    B
)

safe_B = np.maximum(
    B,
    rs * 1.001
)

redshift = np.sqrt(
    np.maximum(
        1.0
        -
        rs / safe_B,
        0.0
    )
)

# Apply gently so the image remains visible.

final *= (
    0.65
    +
    0.35 * redshift[:, :, None]
)


# ============================================================
# GAMMA / DISPLAY CORRECTION
# ============================================================

final = np.clip(
    final,
    0,
    1
)

gamma = 0.65

final = final ** gamma


# ============================================================
# DISPLAY
# ============================================================

print("Rendering image...")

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
    final,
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
    "Schwarzschild Black Hole — V5",
    color="white",
    fontsize=15
)

plt.tight_layout()

plt.show()