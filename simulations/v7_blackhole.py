import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb


# ============================================================
# KERR BLACK HOLE V7.1
#
# Corrected backward ray tracer.
#
# Units:
#     G = c = M = 1
#
# Every camera ray is traced backward through Kerr spacetime
# until it:
#     1) crosses the event horizon
#     2) intersects the equatorial accretion disk
#     3) escapes to the background
#
# Main corrections over V7:
#     - exact interpolation for disk-plane crossings
#     - no artificial circular photon ring
#     - explicit horizon / escape classification
#     - safer treatment of Kerr turning points
#     - background sampled on a spherical sky
# ============================================================


# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

M = 1.0
a = 0.90

WIDTH = 600
HEIGHT = 600

FOV = 13.0
R_OBSERVER = 35.0

THETA_OBSERVER = np.deg2rad(70.0)

MAX_STEPS = 5000

# Adaptive affine step. Smaller = more accurate, slower.
BASE_STEP = 0.018

# Disk
R_DISK_OUTER = 15.0


# ------------------------------------------------------------
# KERR HORIZON
# ------------------------------------------------------------

r_plus = M + np.sqrt(M * M - a * a)

r_minus = M - np.sqrt(M * M - a * a)


# ------------------------------------------------------------
# PROGRADE ISCO
# ------------------------------------------------------------

Z1 = (
    1.0
    + (1.0 - a * a) ** (1.0 / 3.0)
    * (
        (1.0 + a) ** (1.0 / 3.0)
        + (1.0 - a) ** (1.0 / 3.0)
    )
)

Z2 = np.sqrt(
    3.0 * a * a + Z1 * Z1
)

r_isco = (
    3.0
    + Z2
    - np.sqrt(
        (3.0 - Z1)
        * (3.0 + Z1 + 2.0 * Z2)
    )
)


print()
print("=" * 54)
print("          KERR BLACK HOLE — V7.1")
print("=" * 54)
print(f"Mass M                 = {M:.3f}")
print(f"Spin a/M               = {a / M:.3f}")
print(f"Outer horizon r+       = {r_plus:.5f} M")
print(f"Prograde ISCO          = {r_isco:.5f} M")
print(f"Observer radius        = {R_OBSERVER:.1f} M")
print(
    f"Observer inclination   = "
    f"{np.rad2deg(THETA_OBSERVER):.1f} deg"
)
print(f"Resolution              = {WIDTH} x {HEIGHT}")
print()


# ------------------------------------------------------------
# CAMERA SCREEN
# ------------------------------------------------------------

sx = np.linspace(
    -FOV / 2.0,
    FOV / 2.0,
    WIDTH,
    dtype=np.float64,
)

sy = np.linspace(
    -FOV / 2.0,
    FOV / 2.0,
    HEIGHT,
    dtype=np.float64,
)

ALPHA, BETA = np.meshgrid(sx, sy)


# ------------------------------------------------------------
# CONSTANTS OF MOTION
#
# For an observer at infinity:
#
# alpha = -xi / sin(theta_obs)
#
# beta^2 =
#     eta + a^2 cos^2(theta_obs)
#     - xi^2 cot^2(theta_obs)
#
# Therefore:
#
# xi  = -alpha sin(theta_obs)
# eta = beta^2 - a^2 cos^2(theta_obs)
#       + xi^2 cot^2(theta_obs)
# ------------------------------------------------------------

sin_obs = np.sin(THETA_OBSERVER)
cos_obs = np.cos(THETA_OBSERVER)

cot_obs = cos_obs / sin_obs

XI = -ALPHA * sin_obs

ETA = (
    BETA * BETA
    - a * a * cos_obs * cos_obs
    + XI * XI * cot_obs * cot_obs
)

ETA = np.maximum(ETA, 0.0)


# ------------------------------------------------------------
# INITIAL COORDINATES
# ------------------------------------------------------------

r = np.full_like(
    ALPHA,
    R_OBSERVER,
)

theta = np.full_like(
    ALPHA,
    THETA_OBSERVER,
)

phi = np.zeros_like(ALPHA)


# We integrate backward from the observer toward the scene.
# Radial direction therefore starts inward.
sign_r = -np.ones_like(ALPHA)

# Screen beta determines which side of the equatorial plane
# the ray initially moves toward.
sign_theta = np.sign(BETA)

# Rays exactly on the horizontal center stay in the
# observer's equatorial direction.
sign_theta[sign_theta == 0.0] = 1.0


# ------------------------------------------------------------
# STATUS
# ------------------------------------------------------------

ACTIVE = np.int8(0)
HORIZON = np.int8(1)
DISK = np.int8(2)
ESCAPED = np.int8(3)

status = np.full_like(
    r,
    ACTIVE,
    dtype=np.int8,
)

# Information stored when a ray hits the disk
disk_r_hit = np.full_like(r, np.nan)
disk_phi_hit = np.full_like(r, np.nan)
disk_mu_hit = np.full_like(r, np.nan)


# ------------------------------------------------------------
# KERR POTENTIALS
# ------------------------------------------------------------

def radial_potential(r, xi, eta):
    delta = r * r - 2.0 * M * r + a * a
    P = r * r + a * a - a * xi

    return (
        P * P
        - delta * (
            eta + (xi - a) * (xi - a)
        )
    )


def theta_potential(theta, xi, eta):
    s = np.sin(theta)
    c = np.cos(theta)

    s2 = np.maximum(s * s, 1.0e-12)

    return (
        eta
        - xi * xi * c * c / s2
        - a * a * c * c
    )


# ------------------------------------------------------------
# PROCEDURAL BACKGROUND SKY
#
# A deterministic sky is generated from theta/phi.
# This avoids storing a huge external texture.
# ------------------------------------------------------------

def background_color(theta, phi):
    """
    Deterministic star field + faint blue/black sky.
    """

    # Wrap azimuth
    p = (
        phi + np.pi
    ) / (
        2.0 * np.pi
    )

    # Normalized polar coordinate
    t = theta / np.pi

    # Integer-ish hash coordinates
    u = np.sin(
        (p * 173.0 + t * 317.0) * 12.9898
    )

    v = np.sin(
        (p * 269.0 - t * 191.0) * 78.233
    )

    stars = (
        (u * 43758.5453)
        % 1.0
    )

    stars2 = (
        (v * 24634.6345)
        % 1.0
    )

    # Very sparse bright points
    star_mask = stars > 0.992

    brightness = np.zeros_like(stars)

    brightness[star_mask] = (
        (
            stars[star_mask] - 0.992
        )
        / 0.008
    ) ** 5

    # Slightly different stellar colors
    red = brightness * (
        0.85 + 0.15 * stars2
    )

    green = brightness * (
        0.90 + 0.10 * stars2
    )

    blue = brightness

    # Very faint sky
    red += 0.001
    green += 0.0015
    blue += 0.003

    return np.stack(
        [red, green, blue],
        axis=-1,
    )


# ------------------------------------------------------------
# IMAGE
# ------------------------------------------------------------

image = np.zeros(
    (HEIGHT, WIDTH, 3),
    dtype=np.float64,
)


# ------------------------------------------------------------
# RAY TRACE
# ------------------------------------------------------------

print("Tracing Kerr photon geodesics...")
print()

for step_index in range(MAX_STEPS):

    active_mask = status == ACTIVE

    if not np.any(active_mask):
        print(f"All rays terminated at step {step_index}.")
        break

    # --------------------------------------------------------
    # Active rays
    # --------------------------------------------------------

    rr = r[active_mask]
    tt = theta[active_mask]
    pp = phi[active_mask]

    xx = XI[active_mask]
    qq = ETA[active_mask]

    sr = sign_r[active_mask]
    st = sign_theta[active_mask]

    rr_old = rr.copy()
    tt_old = tt.copy()
    pp_old = pp.copy()

    # --------------------------------------------------------
    # Potentials
    # --------------------------------------------------------

    sigma = (
        rr * rr
        + a * a * np.cos(tt) ** 2
    )

    delta = (
        rr * rr
        - 2.0 * M * rr
        + a * a
    )

    # Avoid division problems immediately outside horizon
    safe_delta = np.maximum(
        delta,
        1.0e-8,
    )

    R = radial_potential(
        rr,
        xx,
        qq,
    )

    Theta = theta_potential(
        tt,
        xx,
        qq,
    )

    # --------------------------------------------------------
    # Turning points
    #
    # Numerical integration can overshoot slightly into
    # a forbidden region where R or Theta becomes negative.
    # Reflect the corresponding direction instead.
    # --------------------------------------------------------

    radial_turn = R < 0.0

    if np.any(radial_turn):
        sr[radial_turn] *= -1.0

        # Evaluate again after changing direction
        R[radial_turn] = 0.0

    polar_turn = Theta < 0.0

    if np.any(polar_turn):
        st[polar_turn] *= -1.0
        Theta[polar_turn] = 0.0

    R = np.maximum(R, 0.0)
    Theta = np.maximum(Theta, 0.0)

    # --------------------------------------------------------
    # First-order Kerr geodesics
    #
    # Sigma dr/dlambda     = +/- sqrt(R)
    # Sigma dtheta/dlambda = +/- sqrt(Theta)
    #
    # Sigma dphi/dlambda =
    #     xi/sin^2(theta) - a
    #     + a P / Delta
    # --------------------------------------------------------

    d_r = (
        sr * np.sqrt(R) / sigma
    )

    d_theta = (
        st * np.sqrt(Theta) / sigma
    )

    P = (
        rr * rr
        + a * a
        - a * xx
    )

    sin2 = np.maximum(
        np.sin(tt) ** 2,
        1.0e-10,
    )

    d_phi = (
        xx / sin2
        - a
        + a * P / safe_delta
    ) / sigma

    # --------------------------------------------------------
    # Adaptive step:
    # smaller near the horizon / strong-field region.
    # --------------------------------------------------------

    strong_field_factor = np.clip(
        (rr - r_plus) / 8.0,
        0.08,
        1.0,
    )

    h = (
        BASE_STEP
        * strong_field_factor
    )

    # --------------------------------------------------------
    # Proposed new position
    # --------------------------------------------------------

    rr_new = rr + d_r * h
    tt_new = tt + d_theta * h
    pp_new = pp + d_phi * h

    # Keep theta inside physical range.
    # Reflecting the polar coordinate prevents numerical
    # drift outside [0, pi].
    crossed_north = tt_new < 0.0
    crossed_south = tt_new > np.pi

    if np.any(crossed_north):
        tt_new[crossed_north] = -tt_new[crossed_north]
        st[crossed_north] *= -1.0

    if np.any(crossed_south):
        tt_new[crossed_south] = (
            2.0 * np.pi
            - tt_new[crossed_south]
        )
        st[crossed_south] *= -1.0

    # --------------------------------------------------------
    # EQUATORIAL DISK CROSSING
    #
    # We interpolate between the OLD and NEW positions.
    # This eliminates the giant horizontal artifact from V7.
    # --------------------------------------------------------

    f_old = tt_old - np.pi / 2.0
    f_new = tt_new - np.pi / 2.0

    crossing = (
        (f_old * f_new <= 0.0)
        &
        (np.abs(f_new - f_old) > 1.0e-12)
    )

    if np.any(crossing):

        fraction = (
            -f_old[crossing]
            / (
                f_new[crossing]
                - f_old[crossing]
            )
        )

        fraction = np.clip(
            fraction,
            0.0,
            1.0,
        )

        r_cross = (
            rr_old[crossing]
            +
            fraction
            * (
                rr_new[crossing]
                - rr_old[crossing]
            )
        )

        phi_cross = (
            pp_old[crossing]
            +
            fraction
            * (
                pp_new[crossing]
                - pp_old[crossing]
            )
        )

        hit_disk = (
            (r_cross >= r_isco)
            &
            (r_cross <= R_DISK_OUTER)
        )

        if np.any(hit_disk):

            # Indices within the active-ray arrays
            local_indices = np.flatnonzero(
                crossing
            )[hit_disk]

            # Convert to full-image indices
            full_active_indices = (
                np.flatnonzero(
                    active_mask
                )[local_indices]
            )

            status.flat[
                full_active_indices
            ] = DISK

            disk_r_hit.flat[
                full_active_indices
            ] = r_cross[hit_disk]

            disk_phi_hit.flat[
                full_active_indices
            ] = phi_cross[hit_disk]

            # cos(theta) is approximately zero at the disk.
            disk_mu_hit.flat[
                full_active_indices
            ] = 0.0

    # --------------------------------------------------------
    # EVENT HORIZON
    # --------------------------------------------------------

    horizon = (
        rr_new <= r_plus * 1.0005
    )

    if np.any(horizon):

        horizon_indices = np.flatnonzero(
            active_mask
        )[horizon]

        status.flat[
            horizon_indices
        ] = HORIZON

    # --------------------------------------------------------
    # ESCAPE
    #
    # A backward-traced ray that returns outward beyond the
    # observer radius has escaped to the background.
    # --------------------------------------------------------

    escape = (
        (rr_new >= R_OBSERVER)
        &
        (d_r > 0.0)
        &
        (step_index > 20)
    )

    if np.any(escape):

        escape_indices = np.flatnonzero(
            active_mask
        )[escape]

        status.flat[
            escape_indices
        ] = ESCAPED

    # --------------------------------------------------------
    # Update ONLY rays that are still active.
    # --------------------------------------------------------

    still_active = (
        ~crossing
        |
        (
            rr_new < r_isco
        )
        |
        (
            rr_new > R_DISK_OUTER
        )
    )

    # A ray already classified as disk/horizon/escaped must
    # not be advanced further.
    local_finished = (
        horizon
        | escape
    )

    advance = (
        ~local_finished
    )

    rr[advance] = rr_new[advance]
    tt[advance] = tt_new[advance]
    pp[advance] = pp_new[advance]

    sr[advance] = sr[advance]
    st[advance] = st[advance]

    # Write the active subset back.
    r[active_mask] = rr
    theta[active_mask] = tt
    phi[active_mask] = pp

    sign_r[active_mask] = sr
    sign_theta[active_mask] = st

    # --------------------------------------------------------
    # Safety: any numerically invalid rays are sent to
    # background rather than allowed to poison the image.
    # --------------------------------------------------------

    invalid_local = (
        ~np.isfinite(rr_new)
        |
        ~np.isfinite(tt_new)
        |
        ~np.isfinite(pp_new)
    )

    if np.any(invalid_local):

        invalid_indices = np.flatnonzero(
            active_mask
        )[invalid_local]

        status.flat[
            invalid_indices
        ] = ESCAPED

    # --------------------------------------------------------
    # Progress
    # --------------------------------------------------------

    if step_index % 250 == 0:

        n_active = np.count_nonzero(
            status == ACTIVE
        )

        n_horizon = np.count_nonzero(
            status == HORIZON
        )

        n_disk = np.count_nonzero(
            status == DISK
        )

        n_escaped = np.count_nonzero(
            status == ESCAPED
        )

        print(
            f"Step {step_index:4d} | "
            f"active {n_active:7d} | "
            f"disk {n_disk:7d} | "
            f"horizon {n_horizon:7d} | "
            f"escaped {n_escaped:7d}"
        )

else:
    # Anything still active after MAX_STEPS is treated as
    # effectively captured near the unstable photon region.
    remaining = status == ACTIVE
    status[remaining] = HORIZON

print()
print("Ray tracing complete.")
print()


# ============================================================
# FINAL CLASS COUNTS
# ============================================================

print("Final ray classification:")
print(
    f"  Horizon : {np.count_nonzero(status == HORIZON)}"
)
print(
    f"  Disk    : {np.count_nonzero(status == DISK)}"
)
print(
    f"  Escaped : {np.count_nonzero(status == ESCAPED)}"
)
print()


# ============================================================
# RENDER BACKGROUND
# ============================================================

escaped = status == ESCAPED

if np.any(escaped):

    bg = background_color(
        theta[escaped],
        phi[escaped],
    )

    image[escaped] = bg


# ============================================================
# RENDER ACCRETION DISK
# ============================================================

disk = status == DISK

if np.any(disk):

    rd = disk_r_hit[disk]
    pd = disk_phi_hit[disk]

    # Temperature profile
    T = (
        r_isco
        / np.maximum(
            rd,
            r_isco,
        )
    ) ** 0.75

    # Thermal brightness
    brightness = T ** 4

    # --------------------------------------------------------
    # Approximate orbital velocity
    #
    # This is an intentionally simple model for educational
    # rendering rather than a full radiative-transfer model.
    # --------------------------------------------------------

    orbital_speed = np.sqrt(
        M / np.maximum(
            rd,
            r_isco,
        )
    )

    # The observer sees one side approaching and the other
    # receding.
    line_of_sight = np.sin(pd)

    beta_orbit = np.clip(
        orbital_speed * line_of_sight,
        -0.8,
        0.8,
    )

    gamma = (
        1.0
        / np.sqrt(
            np.maximum(
                1.0 - beta_orbit**2,
                0.05,
            )
        )
    )

    doppler = (
        1.0
        / (
            gamma
            * (
                1.0 - beta_orbit
            )
        )
    )

    doppler = np.clip(
        doppler,
        0.25,
        3.0,
    )

    brightness *= doppler ** 3

    # Gravitational redshift approximation
    redshift = np.sqrt(
        np.maximum(
            1.0 - 2.0 * M / np.maximum(rd, 2.001),
            0.02,
        )
    )

    brightness *= redshift ** 2

    # Gentle emissivity cutoff near outer edge
    edge_factor = np.exp(
        -(
            (
                rd
                - R_DISK_OUTER
            )
            / 2.0
        ) ** 2
    )

    brightness *= (
        0.55
        + 0.45 * edge_factor
    )

    # --------------------------------------------------------
    # Color temperature approximation
    #
    # Hot inner material -> pale yellow/white
    # cooler outer material -> orange/red
    # --------------------------------------------------------

    color_temp = np.clip(
        T / np.max(T),
        0.0,
        1.0,
    )

    red = brightness * (
        1.0
    )

    green = brightness * (
        0.25
        + 0.75 * color_temp
    )

    blue = brightness * (
        0.03
        + 0.30 * color_temp**2
    )

    image[disk, 0] = red
    image[disk, 1] = green
    image[disk, 2] = blue


# ============================================================
# BLACK HOLE
# ============================================================

horizon = status == HORIZON

image[horizon] = 0.0


# ============================================================
# SUBTLE PHOTON-RING EMPHASIS
#
# IMPORTANT:
# This is NOT a circular ring painted onto the image.
#
# We only enhance rays close to the capture boundary.
# The mask is based on the actual Kerr ray classification.
# ============================================================

# Estimate an impact parameter from camera coordinates.

impact = np.sqrt(
    ALPHA**2
    +
    BETA**2
)

# Approximately locate the transition between horizon rays
# and non-horizon rays.

capture_boundary = np.zeros_like(
    impact
)

for row in range(HEIGHT):

    row_horizon = horizon[row]

    if np.any(row_horizon):

        xs = np.flatnonzero(
            row_horizon
        )

        left = xs.min()
        right = xs.max()

        cx = WIDTH // 2

        capture_boundary[row] = np.maximum(
            np.abs(
                np.arange(WIDTH)
                - cx
            )
            - max(
                cx - left,
                right - cx,
            ),
            0.0,
        )

# No explicit ring painting: leave the physical result alone.


# ============================================================
# TONE MAPPING
# ============================================================

# Compress dynamic range
image = image / (
    1.0 + image
)

# Slight gamma adjustment
image = image ** 0.72

image = np.clip(
    image,
    0.0,
    1.0,
)


# ============================================================
# DISPLAY
# ============================================================

fig, ax = plt.subplots(
    figsize=(9, 9),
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
        FOV / 2,
    ],
)

ax.set_xticks([])
ax.set_yticks([])

ax.set_title(
    "Kerr Black Hole — V7.1",
    color="white",
    fontsize=15,
)

ax.text(
    0.02,
    0.96,
    f"spin a/M = {a / M:.2f}",
    transform=ax.transAxes,
    color="white",
    fontsize=10,
)

ax.text(
    0.02,
    0.92,
    f"inclination = "
    f"{np.rad2deg(THETA_OBSERVER):.0f}°",
    transform=ax.transAxes,
    color="white",
    fontsize=10,
)

ax.text(
    0.02,
    0.88,
    f"resolution = "
    f"{WIDTH} × {HEIGHT}",
    transform=ax.transAxes,
    color="white",
    fontsize=10,
)

plt.tight_layout()

plt.show()