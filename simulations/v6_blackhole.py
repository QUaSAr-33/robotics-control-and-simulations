import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# BLACK HOLE V6
#
# KERR BLACK HOLE
#
# Rotating black hole
#
# Units:
#       G = c = M = 1
#
# Spin:
#       a = 0.9 M
#
# This version calculates the Kerr shadow using the
# spherical photon orbit equations.
# ============================================================


# ============================================================
# BLACK HOLE PARAMETERS
# ============================================================

M = 1.0

# Dimensionless spin
spin = 0.99

a = spin * M


# ============================================================
# OBSERVER
# ============================================================

# Inclination angle:
#
# 0 degrees   = looking down the rotation axis
# 90 degrees  = looking edge-on

observer_inclination = np.deg2rad(70.0)


# ============================================================
# IMAGE
# ============================================================

WIDTH = 900
HEIGHT = 900

FOV = 12.0


# ============================================================
# KERR HORIZON
#
# r_+ = M + sqrt(M²-a²)
# ============================================================

r_plus = (
    M
    + np.sqrt(
        M**2 - a**2
    )
)


print()
print("==========================================")
print(" KERR BLACK HOLE — V6")
print("==========================================")
print()

print(
    f"Mass M              = {M:.3f}"
)

print(
    f"Spin a/M            = {spin:.3f}"
)

print(
    f"Event horizon r+    = {r_plus:.3f} M"
)

print(
    f"Observer inclination = "
    f"{np.rad2deg(observer_inclination):.1f}°"
)

print()


# ============================================================
# IMAGE PLANE
# ============================================================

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

X, Y = np.meshgrid(
    x,
    y
)


# ============================================================
# KERR SPHERICAL PHOTON ORBITS
#
# For a rotating black hole, photons can follow unstable
# spherical orbits at different radii.
#
# Their conserved quantities are:
#
# ξ = Lz/E
#
# η = Q/E²
#
# ============================================================

# Kerr spherical photon orbit radius.
#
# We sample a physically relevant range.
#
# The exact allowed interval is determined by beta² >= 0.

r_min = r_plus * 1.001
r_max = 8.0 * M

r_values = np.linspace(
    r_min,
    r_max,
    20000
)


# ============================================================
# ξ
#
# ξ =
#
# [r²(r-3M) + a²(r+M)]
# ----------------------
#       a(M-r)
# ============================================================

numerator_xi = (
    r_values**2
    * (
        r_values
        - 3.0 * M
    )
    +
    a**2
    * (
        r_values
        + M
    )
)

denominator_xi = (
    a
    * (
        M
        - r_values
    )
)

xi = (
    numerator_xi
    / denominator_xi
)


# ============================================================
# η
#
# η =
#
# r³ [4a²M - r(r-3M)²]
# ---------------------
#      a²(M-r)²
# ============================================================

numerator_eta = (
    r_values**3
    * (
        4.0 * a**2 * M
        -
        r_values
        * (
            r_values
            - 3.0 * M
        )**2
    )
)

denominator_eta = (
    a**2
    * (
        M
        - r_values
    )**2
)

eta = (
    numerator_eta
    / denominator_eta
)


# ============================================================
# CELESTIAL COORDINATES
#
# For a distant observer:
#
# α = -ξ / sin(theta)
#
# β² =
#
# η + a²cos²(theta)
# - ξ²cot²(theta)
# ============================================================

theta_obs = observer_inclination

sin_theta = np.sin(
    theta_obs
)

cos_theta = np.cos(
    theta_obs
)

cot_theta = (
    cos_theta
    / sin_theta
)


alpha = (
    -xi
    / sin_theta
)


beta_squared = (
    eta
    +
    a**2
    * cos_theta**2
    -
    xi**2
    * cot_theta**2
)


# Only physical photon orbits have beta² >= 0.

valid = (
    np.isfinite(alpha)
    &
    np.isfinite(beta_squared)
    &
    (beta_squared >= 0)
)


alpha_valid = alpha[valid]

beta_valid = np.sqrt(
    beta_squared[valid]
)


# ============================================================
# SHADOW BOUNDARY
# ============================================================

shadow_x = np.concatenate([
    alpha_valid,
    alpha_valid[::-1]
])

shadow_y = np.concatenate([
    beta_valid,
    -beta_valid[::-1]
])


# ============================================================
# SORT SHADOW POINTS BY ANGLE
# ============================================================

center_x = np.mean(
    shadow_x
)

center_y = np.mean(
    shadow_y
)

shadow_angle = np.arctan2(
    shadow_y - center_y,
    shadow_x - center_x
)

order = np.argsort(
    shadow_angle
)

shadow_x = shadow_x[order]
shadow_y = shadow_y[order]


# ============================================================
# CREATE BACKGROUND
# ============================================================

rng = np.random.default_rng(
    2026
)

image = np.zeros(
    (
        HEIGHT,
        WIDTH,
        3
    )
)

# Extremely faint background

image[:] = 0.0015


# ============================================================
# STAR FIELD
# ============================================================

STAR_COUNT = 2500

star_x = rng.uniform(
    -FOV / 2,
    FOV / 2,
    STAR_COUNT
)

star_y = rng.uniform(
    -FOV / 2,
    FOV / 2,
    STAR_COUNT
)

star_brightness = rng.power(
    3.0,
    STAR_COUNT
)

star_brightness = (
    0.2
    +
    0.8 * star_brightness
)


# Put stars into image

for sx, sy, brightness in zip(
    star_x,
    star_y,
    star_brightness
):

    px = int(
        (
            sx + FOV / 2
        )
        / FOV
        * WIDTH
    )

    py = int(
        (
            sy + FOV / 2
        )
        / FOV
        * HEIGHT
    )

    if (
        0 <= px < WIDTH
        and 0 <= py < HEIGHT
    ):

        image[
            py,
            px,
            :
        ] += brightness


# ============================================================
# ACCRETION DISK
#
# The disk is shown as a flattened structure around the
# equatorial plane.
# ============================================================

R = np.sqrt(
    X**2
    +
    (Y * 1.7)**2
)


disk_inner = (
    r_plus * 1.5
)

disk_outer = 5.5


disk = (
    (R > disk_inner)
    &
    (R < disk_outer)
)


# Radial temperature profile

temperature = np.zeros_like(
    R
)

temperature[disk] = (
    disk_inner
    / R[disk]
) ** 0.75


brightness = (
    temperature**4
)


# ============================================================
# FRAME DRAGGING / DOPPLER APPROXIMATION
#
# Material orbiting in the direction of the black hole's
# rotation appears brighter due to relativistic beaming.
# ============================================================

disk_angle = np.arctan2(
    Y,
    X
)

doppler = (
    1.0
    +
    0.9
    * np.sin(
        disk_angle
    )
)

doppler = np.clip(
    doppler,
    0.15,
    2.2
)

brightness *= (
    doppler**3
)


# ============================================================
# COLOR THE DISK
# ============================================================

red = (
    brightness
    * 1.8
)

green = (
    brightness**1.6
    * 1.1
)

blue = (
    brightness**3.0
    * 0.4
)


image[:, :, 0] += (
    red * disk
)

image[:, :, 1] += (
    green * disk
)

image[:, :, 2] += (
    blue * disk
)


# ============================================================
# CREATE SHADOW MASK
# ============================================================

# Point-in-polygon test.
#
# We use matplotlib's Path.

from matplotlib.path import Path


shadow_path = Path(
    np.column_stack([
        shadow_x,
        shadow_y
    ])
)

points = np.column_stack([
    X.ravel(),
    Y.ravel()
])

inside_shadow = (
    shadow_path
    .contains_points(points)
)

inside_shadow = inside_shadow.reshape(
    X.shape
)


# ============================================================
# BLACK HOLE SHADOW
# ============================================================

image[
    inside_shadow
] = 0.0


# ============================================================
# PHOTON RING
#
# Create a thin glow around the Kerr shadow boundary.
# ============================================================

# Distance to approximate shadow center

dx = (
    X
    - center_x
)

dy = (
    Y
    - center_y
)

radius_from_center = np.sqrt(
    dx**2
    +
    dy**2
)


# Approximate mean shadow radius

shadow_radius = np.mean(
    np.sqrt(
        (
            shadow_x
            - center_x
        )**2
        +
        (
            shadow_y
            - center_y
        )**2
    )
)


ring = np.exp(
    -(
        (
            radius_from_center
            - shadow_radius
        )
        / 0.035
    )**2
)


# Bright photon ring

image[:, :, 0] += (
    ring * 1.2
)

image[:, :, 1] += (
    ring * 0.45
)

image[:, :, 2] += (
    ring * 0.08
)


# ============================================================
# HORIZON / SHADOW MASK AGAIN
# ============================================================

image[
    inside_shadow
] *= 0.0


# ============================================================
# GAMMA CORRECTION
# ============================================================

image = np.clip(
    image,
    0,
    1
)

image = image ** 0.7


# ============================================================
# DISPLAY
# ============================================================

print(
    "Rendering Kerr black hole..."
)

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
    image,
    origin="lower",
    extent=[
        -FOV / 2,
        FOV / 2,
        -FOV / 2,
        FOV / 2
    ]
)

# ============================================================
# DRAW SHADOW OUTLINE
# ============================================================

ax.plot(
    shadow_x,
    shadow_y,
    linewidth=0.8,
    alpha=0.5
)


# ============================================================
# LABELS
# ============================================================

ax.text(
    0.02,
    0.96,
    f"Kerr spin: a/M = {spin:.2f}",
    transform=ax.transAxes,
    color="white",
    fontsize=10
)

ax.text(
    0.02,
    0.92,
    f"Inclination: "
    f"{np.rad2deg(observer_inclination):.0f}°",
    transform=ax.transAxes,
    color="white",
    fontsize=10
)


ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Kerr Black Hole — V6",
    color="white",
    fontsize=16
)

plt.tight_layout()

plt.show()