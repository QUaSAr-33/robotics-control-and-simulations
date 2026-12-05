"""
N-Body Gravity Simulation
=========================
Controls:
  Scroll Wheel   : Zoom in/out
  Middle Mouse   : Pan (drag)
  Right Click    : Pan (drag)
  R              : Reset simulation
  +/-            : Add/remove bodies (100 at a time)
  T              : Toggle trails
  C              : Toggle color by velocity
  SPACE          : Pause/unpause
  ESC            : Quit
  1-5            : Set body count preset (500/1000/2000/3500/5000)
"""

import numpy as np
import pygame
import sys
import time

# ── Simulation parameters ────────────────────────────────────────────────────
N_BODIES      = 1500         # default starting count
G             = 6.674e-1      # gravitational constant (scaled for visuals)
SOFTENING     = 4.0           # softening length to prevent singularities
DT            = 0.05        # time step
COLLISION_R   = 2.5           # merge radius (pixels in sim-space)
MAX_TRAIL_LEN = 60            # frames per trail segment

# ── Display ───────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 1280, 800
BG_COLOR      = (4, 4, 12)
FPS_CAP       = 60

# ── Mass / velocity distribution ─────────────────────────────────────────────
MASS_MIN, MASS_MAX = 0.50, 80.0
VEL_SCALE          = 0.06       # initial velocity spread
SPACE_RADIUS       = 400.0     # initial spawn radius

# ─────────────────────────────────────────────────────────────────────────────

def init_bodies(n, galaxy=True):
    """Initialize bodies with optional galaxy-like structure."""
    if galaxy:
        # Two-arm spiral tendency + central concentration
        angle  = np.random.uniform(0, 2 * np.pi, n)
        r_dist = np.abs(np.random.normal(0, SPACE_RADIUS * 0.4, n))
        r_dist = np.clip(r_dist, 5, SPACE_RADIUS)

        # Add spiral arm winding
        arm    = np.random.randint(0, 2, n) * np.pi
        angle += arm + r_dist / SPACE_RADIUS * 3.5

        pos = np.zeros((n, 2))
        pos[:, 0] = r_dist * np.cos(angle)
        pos[:, 1] = r_dist * np.sin(angle) * 0.45   # flatten to disc

        # Circular orbital velocity + dispersion
        v_orb = np.sqrt(G * n * 2.0 / (r_dist + SOFTENING * 5))
        vel   = np.zeros((n, 2))
        vel[:, 0] = -v_orb * np.sin(angle) + np.random.normal(0, VEL_SCALE, n)
        vel[:, 1] =  v_orb * np.cos(angle) * 0.45 + np.random.normal(0, VEL_SCALE, n)
    else:
        pos = np.random.uniform(-SPACE_RADIUS, SPACE_RADIUS, (n, 2))
        vel = np.random.normal(0, VEL_SCALE, (n, 2))

    mass = np.random.uniform(MASS_MIN, MASS_MAX, n)

    # Heavy central bodies to seed clustering
    n_heavy = max(1, n // 50)
    mass[:n_heavy] = np.random.uniform(20, 60, n_heavy)
    pos[:n_heavy]  = np.random.normal(0, SPACE_RADIUS * 0.08, (n_heavy, 2))
    vel[:n_heavy] *= 0.1

    return pos.copy(), vel.copy(), mass.copy()


def compute_forces(pos, mass):
    """Vectorized O(N²) gravitational force computation."""
    n    = len(mass)
    # dx[i,j] = pos[j,0] - pos[i,0]
    dx   = pos[:, 0:1] - pos[None, :, 0]   # (n,1) - (1,n) → (n,n)
    dy   = pos[:, 1:2] - pos[None, :, 1]

    dist2 = dx * dx + dy * dy + SOFTENING * SOFTENING
    dist3 = dist2 ** 1.5

    # Force contribution: F_i += G * m_j * (r_j - r_i) / |r_j-r_i|^3
    fx = G * np.sum(mass[None, :] * dx / dist3, axis=1)
    fy = G * np.sum(mass[None, :] * dy / dist3, axis=1)

    return np.stack([fx, fy], axis=1)


def handle_collisions(pos, vel, mass):
    """Merge bodies that overlap (inelastic collision, momentum conserved)."""
    n       = len(mass)
    merged  = np.zeros(n, dtype=bool)
    keep    = []
    new_pos, new_vel, new_mass = [], [], []

    for i in range(n):
        if merged[i]:
            continue
        dx  = pos[i, 0] - pos[:, 0]
        dy  = pos[i, 1] - pos[:, 1]
        d   = np.sqrt(dx * dx + dy * dy)
        # Merge radius scales with mass (larger bodies eat smaller ones)
        r_i = COLLISION_R * (mass[i] / MASS_MIN) ** 0.33
        hits = np.where((d < r_i) & (~merged) & (np.arange(n) != i))[0]

        if len(hits) == 0:
            keep.append(i)
        else:
            partners = np.append(hits, i)
            m_tot    = mass[partners].sum()
            p_x      = (mass[partners] * vel[partners, 0]).sum()
            p_y      = (mass[partners] * vel[partners, 1]).sum()
            cx       = (mass[partners] * pos[partners, 0]).sum() / m_tot
            cy       = (mass[partners] * pos[partners, 1]).sum() / m_tot

            new_pos.append([cx, cy])
            new_vel.append([p_x / m_tot, p_y / m_tot])
            new_mass.append(min(m_tot, MASS_MAX * 5))   # cap to avoid runaway
            merged[partners] = True
            merged[i]        = True

    # Add survivors
    if keep:
        new_pos  = list(pos[keep])  + new_pos
        new_vel  = list(vel[keep])  + new_vel
        new_mass = list(mass[keep]) + new_mass

    if not new_pos:
        return pos, vel, mass

    return (np.array(new_pos, dtype=np.float64),
            np.array(new_vel, dtype=np.float64),
            np.array(new_mass, dtype=np.float64))


def velocity_color(speed, vmin, vmax):
    """Map speed to a fire→blue palette."""
    t = np.clip((speed - vmin) / (vmax - vmin + 1e-9), 0, 1)
    # low speed = blue-white, high speed = orange-red
    r = int(30  + 225 * t)
    g = int(100 - 60  * t)
    b = int(255 - 230 * t)
    return (r, g, b)


def mass_color(m, mmin, mmax):
    """Map mass to a cool/dim palette: dim blue → bright gold."""
    t = np.clip((m - mmin) / (mmax - mmin + 1e-9), 0, 1)
    r = int(80  + 175 * t)
    g = int(100 + 100 * t)
    b = int(200 -  50 * t)
    return (r, g, b)


class Camera:
    def __init__(self):
        self.x, self.y  = 0.0, 0.0   # offset in sim-space
        self.zoom       = 1.0
        self.drag_start = None
        self.drag_origin= None

    def sim_to_screen(self, pos):
        cx, cy = WIDTH / 2, HEIGHT / 2
        sx = (pos[:, 0] - self.x) * self.zoom + cx
        sy = (pos[:, 1] - self.y) * self.zoom + cy
        return np.stack([sx, sy], axis=1)

    def screen_to_sim(self, sx, sy):
        cx, cy = WIDTH / 2, HEIGHT / 2
        x = (sx - cx) / self.zoom + self.x
        y = (sy - cy) / self.zoom + self.y
        return x, y

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:   # scroll up → zoom in
                mx, my = pygame.mouse.get_pos()
                sx, sy = self.screen_to_sim(mx, my)
                self.zoom *= 1.12
                # zoom toward cursor
                self.x = sx - (mx - WIDTH/2)  / self.zoom
                self.y = sy - (my - HEIGHT/2) / self.zoom
            elif event.button == 5:  # scroll down → zoom out
                mx, my = pygame.mouse.get_pos()
                sx, sy = self.screen_to_sim(mx, my)
                self.zoom /= 1.12
                self.zoom  = max(self.zoom, 0.05)
                self.x     = sx - (mx - WIDTH/2)  / self.zoom
                self.y     = sy - (my - HEIGHT/2) / self.zoom
            elif event.button in (2, 3):  # middle/right drag
                self.drag_start  = pygame.mouse.get_pos()
                self.drag_origin = (self.x, self.y)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (2, 3):
                self.drag_start = None
        elif event.type == pygame.MOUSEMOTION:
            if self.drag_start:
                mx, my = pygame.mouse.get_pos()
                dx = (mx - self.drag_start[0]) / self.zoom
                dy = (my - self.drag_start[1]) / self.zoom
                self.x = self.drag_origin[0] - dx
                self.y = self.drag_origin[1] - dy


def draw_hud(screen, font, n, fps, paused, color_vel, show_trail, zoom):
    lines = [
        f"Bodies: {n}",
        f"FPS: {fps:.0f}",
        f"Zoom: {zoom:.2f}x",
        f"[SPACE] {'Resume' if paused else 'Pause'}",
        f"[T] Trails: {'ON' if show_trail else 'OFF'}",
        f"[C] Color by: {'Velocity' if color_vel else 'Mass'}",
        f"[+/-] Bodies ±100",
        f"[R] Reset   [ESC] Quit",
        f"[1-5] Presets",
        f"RMB/MMB drag to pan",
    ]
    for i, line in enumerate(lines):
        surf = font.render(line, True, (160, 180, 200))
        screen.blit(surf, (10, 10 + i * 18))


def run():
    pygame.init()
    screen  = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("N-Body Gravity Simulation")
    clock   = pygame.time.Clock()
    font    = pygame.font.SysFont("monospace", 13)

    camera     = Camera()
    paused     = False
    show_trail = True
    color_vel  = True
    n          = N_BODIES

    pos, vel, mass = init_bodies(n)
    trails = [[] for _ in range(n)]   # trail history per body

    step       = 0
    fps_timer  = time.time()
    fps_val    = 0.0

    presets = {
        pygame.K_1: 500,
        pygame.K_2: 1000,
        pygame.K_3: 2000,
        pygame.K_4: 3500,
        pygame.K_5: 5000,
    }

    while True:
        # ── Events ───────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            camera.handle_event(event)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_t:
                    show_trail = not show_trail
                    if not show_trail:
                        trails = [[] for _ in range(len(mass))]
                elif event.key == pygame.K_c:
                    color_vel = not color_vel
                elif event.key == pygame.K_r:
                    pos, vel, mass = init_bodies(n)
                    trails = [[] for _ in range(n)]
                    step   = 0
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    add = 100
                    new_pos, new_vel, new_mass = init_bodies(add, galaxy=False)
                    pos   = np.vstack([pos,  new_pos])
                    vel   = np.vstack([vel,  new_vel])
                    mass  = np.append(mass, new_mass)
                    trails.extend([[] for _ in range(add)])
                    n += add
                elif event.key == pygame.K_MINUS:
                    remove = min(100, len(mass) - 10)
                    pos    = pos[:-remove]
                    vel    = vel[:-remove]
                    mass   = mass[:-remove]
                    trails = trails[:-remove]
                    n      = len(mass)
                elif event.key in presets:
                    n = presets[event.key]
                    pos, vel, mass = init_bodies(n)
                    trails = [[] for _ in range(n)]
                    step   = 0

        # ── Physics ──────────────────────────────────────────────────────────
        if not paused:
            # Leapfrog integrator
            acc  = compute_forces(pos, mass)
            vel += acc * DT * 0.5
            pos += vel * DT
            acc  = compute_forces(pos, mass)
            vel += acc * DT * 0.5

            # Collisions every 5 steps (expensive)
            if step % 5 == 0:
                old_n  = len(mass)
                pos, vel, mass = handle_collisions(pos, vel, mass)
                new_n  = len(mass)
                if new_n != old_n:
                    # Trim trails if bodies merged
                    trails = trails[:new_n]
                    n      = new_n

            # Update trails
            if show_trail:
                scr = camera.sim_to_screen(pos)
                for i in range(min(n, len(trails))):
                    sx, sy = scr[i]
                    if 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                        trails[i].append((int(sx), int(sy)))
                        if len(trails[i]) > MAX_TRAIL_LEN:
                            trails[i].pop(0)
                    else:
                        if trails[i]:
                            trails[i].pop(0)

            step += 1

        # ── Render ───────────────────────────────────────────────────────────
        screen.fill(BG_COLOR)

        scr_pos  = camera.sim_to_screen(pos)
        speeds   = np.linalg.norm(vel, axis=1)
        v_min, v_max = speeds.min(), speeds.max()
        m_min, m_max = mass.min(), mass.max()

        # Draw trails
        if show_trail:
            for i, trail in enumerate(trails):
                if len(trail) < 2:
                    continue
                if color_vel and i < len(speeds):
                    base_col = velocity_color(speeds[i], v_min, v_max)
                else:
                    base_col = mass_color(mass[i], m_min, m_max) if i < len(mass) else (100,100,200)
                for j in range(1, len(trail)):
                    alpha = j / len(trail)
                    col   = tuple(int(c * alpha * 0.5) for c in base_col)
                    pygame.draw.line(screen, col, trail[j-1], trail[j], 1)

        # Draw bodies
        for i in range(n):
            sx, sy = scr_pos[i]
            if not (0 <= sx < WIDTH and 0 <= sy < HEIGHT):
                continue
            radius = max(1, int((mass[i] / MASS_MIN) ** 0.33 * camera.zoom * 0.7))
            radius = min(radius, 15)

            if color_vel:
                col = velocity_color(speeds[i], v_min, v_max)
            else:
                col = mass_color(mass[i], m_min, m_max)

            # Glow for massive bodies
            if mass[i] > MASS_MAX * 1.5 and radius >= 3:
                glow_surf = pygame.Surface((radius*6, radius*6), pygame.SRCALPHA)
                gc = (min(255, col[0]+60), min(255, col[1]+40), min(255, col[2]+20), 40)
                pygame.draw.circle(glow_surf, gc, (radius*3, radius*3), radius*3)
                screen.blit(glow_surf, (int(sx)-radius*3, int(sy)-radius*3))

            pygame.draw.circle(screen, col, (int(sx), int(sy)), radius)

        # FPS calculation
        now = time.time()
        if now - fps_timer >= 0.5:
            fps_val   = clock.get_fps()
            fps_timer = now

        draw_hud(screen, font, n, fps_val, paused, color_vel, show_trail, camera.zoom)

        if paused:
            txt = font.render("── PAUSED ──", True, (255, 200, 80))
            screen.blit(txt, (WIDTH//2 - 50, 10))

        pygame.display.flip()
        clock.tick(FPS_CAP)


if __name__ == "__main__":
    run()