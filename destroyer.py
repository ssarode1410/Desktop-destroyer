import array
import math
import os
import random
import sys
import mss
import pygame

# Fix Windows 11 per-monitor DPI scaling so multi-monitor coordinates match native pixels
if sys.platform == "win32":
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        ctypes.windll.user32.SetProcessDPIAware()

SAMPLE_RATE = 22050
ICON_SCALE = 1.25
PAINT_COLORS = [
    (255, 45, 85),
    (50, 215, 75),
    (10, 132, 255),
    (255, 214, 10),
    (191, 90, 242),
    (255, 159, 10),
    (100, 210, 255),
]


# ---------------------------------------------------------------------------
# Procedural Sound Synthesis
# ---------------------------------------------------------------------------
def build_sound(samples):
    buf = array.array("h", (max(-32767, min(32767, int(s * 32767))) for s in samples))
    return pygame.mixer.Sound(buffer=buf)

def sc(val):
    return max(1, int(round(val * ICON_SCALE)))


def create_sound_bank():
    sounds = {}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(SAMPLE_RATE, -16, 1, 512)
    except pygame.error:
        return sounds

    # 1. Hammer: heavy low thud + glass crack
    n = int(SAMPLE_RATE * 0.28)
    s_hammer = []
    for i in range(n):
        t = i / SAMPLE_RATE
        thud = math.sin(math.tau * (110 * math.exp(-t * 14)) * t) * math.exp(-t * 16) * 0.75
        crack = random.uniform(-1, 1) * math.exp(-t * 28) * 0.55 if t < 0.16 else 0.0
        s_hammer.append(thud + crack)
    sounds["hammer"] = build_sound(s_hammer)

    # 2. Machine Gun: sharp punchy crack
    n = int(SAMPLE_RATE * 0.09)
    s_gun = []
    for i in range(n):
        t = i / SAMPLE_RATE
        pop = math.sin(math.tau * (180 * math.exp(-t * 35)) * t) * math.exp(-t * 30) * 0.5
        noise = random.uniform(-1, 1) * math.exp(-t * 42) * 0.85
        s_gun.append(pop + noise)
    sounds["gun"] = build_sound(s_gun)

    # 3. Flamethrower: looping filtered roar
    n = int(SAMPLE_RATE * 0.6)
    s_fire = []
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        lp = lp * 0.88 + random.uniform(-1, 1) * 0.12
        wobble = 0.75 + 0.25 * math.sin(math.tau * 7.0 * t)
        s_fire.append(lp * 2.2 * wobble)
    sounds["fire"] = build_sound(s_fire)
    sounds["fire"].set_volume(0.55)

    # 4. Chainsaw: looping gritty sawtooth engine + buzz
    n = int(SAMPLE_RATE * 0.45)
    s_saw = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 68.0 + 14.0 * math.sin(math.tau * 11.0 * t)
        phase = (phase + freq / SAMPLE_RATE) % 1.0
        saw = (2.0 * phase - 1.0) * 0.35
        buzz = random.uniform(-0.22, 0.22)
        s_saw.append(saw + buzz)
    sounds["chainsaw"] = build_sound(s_saw)
    sounds["chainsaw"].set_volume(0.5)

    # 5. Paintball: pneumatic pop + splat
    n = int(SAMPLE_RATE * 0.14)
    s_paint = []
    for i in range(n):
        t = i / SAMPLE_RATE
        thwip = math.sin(math.tau * (420 * math.exp(-t * 24) + 90) * t) * math.exp(-t * 25) * 0.65
        splat = random.uniform(-1, 1) * math.exp(-((t - 0.035) * 45) ** 2) * 0.45
        s_paint.append(thwip + splat)
    sounds["paintball"] = build_sound(s_paint)

    # 6. Termite spawn: woody click
    n = int(SAMPLE_RATE * 0.05)
    s_bug = [math.sin(math.tau * 900 * (i / SAMPLE_RATE)) * math.exp(-(i / SAMPLE_RATE) * 90) * 0.35 for i in range(n)]
    sounds["termite"] = build_sound(s_bug)

    # 7. Washer / Reset: soft airy chime
    n = int(SAMPLE_RATE * 0.18)
    s_wash = []
    for i in range(n):
        t = i / SAMPLE_RATE
        s_wash.append((math.sin(math.tau * 520 * t) + math.sin(math.tau * 780 * t)) * 0.2 * math.exp(-t * 14))
    sounds["wash"] = build_sound(s_wash)

    # 8. Stamp / Sticker: rubber-stamp ka-chunk
    n = int(SAMPLE_RATE * 0.14)
    s_stamp = []
    for i in range(n):
        t = i / SAMPLE_RATE
        chunk = math.sin(math.tau * (135 * math.exp(-t * 22)) * t) * math.exp(-t * 28) * 0.85
        slap = random.uniform(-1, 1) * math.exp(-t * 65) * 0.4
        s_stamp.append(chunk + slap)
    sounds["stamp"] = build_sound(s_stamp)

    # 9. Laser Beam: looping high-energy hum + plasma sizzle
    n = int(SAMPLE_RATE * 0.4)
    s_laser = []
    for i in range(n):
        t = i / SAMPLE_RATE
        hum = math.sin(math.tau * 185 * t) * 0.28 + math.sin(math.tau * 370 * t) * 0.18
        mod = 0.8 + 0.2 * math.sin(math.tau * 22 * t)
        sizzle = random.uniform(-0.18, 0.18)
        s_laser.append(hum * mod + sizzle)
    sounds["laser"] = build_sound(s_laser)
    sounds["laser"].set_volume(0.5)

    # 10a. Bomb plant / fuse hiss
    n = int(SAMPLE_RATE * 0.22)
    s_fuse = []
    for i in range(n):
        t = i / SAMPLE_RATE
        beep = math.sin(math.tau * 880 * t) * math.exp(-t * 35) * 0.4
        hiss = random.uniform(-1, 1) * math.exp(-t * 10) * 0.22
        s_fuse.append(beep + hiss)
    sounds["fuse"] = build_sound(s_fuse)

    # 10b. Bomb explosion: deep sub-bass boom + decaying rumble
    n = int(SAMPLE_RATE * 0.75)
    s_boom = []
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        sub = math.sin(math.tau * (78 * math.exp(-t * 6.5) + 28) * t) * math.exp(-t * 4.5) * 0.9
        lp = lp * 0.82 + random.uniform(-1, 1) * 0.18
        rumble = lp * math.exp(-t * 3.8) * 1.4
        crack = random.uniform(-1, 1) * math.exp(-t * 35) * 0.5
        s_boom.append(sub + rumble + crack)
    sounds["explosion"] = build_sound(s_boom)

    return sounds


# ---------------------------------------------------------------------------
# Procedural Stamps & Stickers
# ---------------------------------------------------------------------------
def make_ghost(surface):
    ghost = surface.copy()
    ghost.fill((255, 255, 255, 150), special_flags=pygame.BLEND_RGBA_MULT)
    return ghost


def make_rubber_stamp(text, color):
    font = pygame.font.SysFont("impact", 34)
    txt = font.render(text, True, color)
    pad_x, pad_y = 18, 10
    w, h = txt.get_width() + pad_x * 2, txt.get_height() + pad_y * 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, (*color, 28), (4, 4, w - 8, h - 8), border_radius=8)
    pygame.draw.rect(surf, (*color, 230), (3, 3, w - 6, h - 6), width=5, border_radius=8)
    pygame.draw.rect(surf, (*color, 180), (9, 9, w - 18, h - 18), width=2, border_radius=5)
    surf.blit(txt, (pad_x, pad_y))
    for _ in range(90):
        rx, ry = random.randint(0, w - 1), random.randint(0, h - 1)
        if surf.get_at((rx, ry)).a > 0:
            surf.set_at((rx, ry), (0, 0, 0, 0))
    return surf


def create_stickers():
    stickers = []

    s1 = make_rubber_stamp("DESTROYED", (220, 35, 35))
    stickers.append(("DESTROYED", s1, make_ghost(s1)))

    s2 = make_rubber_stamp("TOP SECRET", (30, 85, 210))
    stickers.append(("TOP SECRET", s2, make_ghost(s2)))

    s3 = pygame.Surface((160, 140), pygame.SRCALPHA)
    cx, cy = 80, 70
    outer_pts, inner_pts = [], []
    spikes = 14
    for i in range(spikes * 2):
        ang = (i / (spikes * 2)) * math.tau
        r_out = 68 if i % 2 == 0 else 44
        r_in = 58 if i % 2 == 0 else 36
        outer_pts.append((cx + math.cos(ang) * r_out, cy + math.sin(ang) * (r_out * 0.85)))
        inner_pts.append((cx + math.cos(ang) * r_in, cy + math.sin(ang) * (r_in * 0.85)))
    pygame.draw.polygon(s3, (255, 255, 255), outer_pts)
    pygame.draw.polygon(s3, (225, 35, 35), inner_pts)
    pygame.draw.polygon(s3, (255, 215, 20), [(cx + (x - cx) * 0.82, cy + (y - cy) * 0.82) for x, y in inner_pts])
    b_font = pygame.font.SysFont("impact", 32)
    b_shd = b_font.render("BOOM!", True, (25, 20, 20))
    b_txt = b_font.render("BOOM!", True, (220, 30, 30))
    s3.blit(b_shd, (cx - b_txt.get_width() // 2 + 2, cy - b_txt.get_height() // 2 + 2))
    s3.blit(b_txt, (cx - b_txt.get_width() // 2, cy - b_txt.get_height() // 2))
    stickers.append(("BOOM!", s3, make_ghost(s3)))

    s4 = pygame.Surface((130, 118), pygame.SRCALPHA)
    pygame.draw.polygon(s4, (255, 255, 255), [(65, 6), (124, 112), (6, 112)])
    pygame.draw.polygon(s4, (25, 25, 28), [(65, 11), (118, 108), (12, 108)])
    pygame.draw.polygon(s4, (255, 205, 15), [(65, 18), (112, 104), (18, 104)])
    pygame.draw.rect(s4, (25, 25, 28), (60, 40, 10, 36), border_radius=4)
    pygame.draw.circle(s4, (25, 25, 28), (65, 89), 6)
    stickers.append(("DANGER", s4, make_ghost(s4)))

    s5 = pygame.Surface((116, 124), pygame.SRCALPHA)
    pygame.draw.circle(s5, (255, 255, 255), (58, 52), 44)
    pygame.draw.rect(s5, (255, 255, 255), (30, 74, 56, 38), border_radius=12)
    pygame.draw.circle(s5, (30, 30, 36), (58, 52), 38)
    pygame.draw.rect(s5, (30, 30, 36), (36, 74, 44, 32), border_radius=8)
    pygame.draw.circle(s5, (240, 240, 245), (43, 52), 11)
    pygame.draw.circle(s5, (240, 240, 245), (73, 52), 11)
    pygame.draw.polygon(s5, (240, 240, 245), [(58, 62), (52, 74), (64, 74)])
    for tx in (46, 54, 62, 70):
        pygame.draw.line(s5, (240, 240, 245), (tx, 88), (tx, 104), 3)
    stickers.append(("SKULL", s5, make_ghost(s5)))

    s6 = pygame.Surface((110, 110), pygame.SRCALPHA)
    pygame.draw.circle(s6, (255, 255, 255), (55, 55), 50)
    pygame.draw.circle(s6, (25, 25, 28), (55, 55), 46)
    pygame.draw.circle(s6, (255, 215, 35), (55, 55), 42)
    pygame.draw.ellipse(s6, (25, 25, 28), (36, 35, 10, 16))
    pygame.draw.ellipse(s6, (25, 25, 28), (64, 35, 10, 16))
    pygame.draw.arc(s6, (25, 25, 28), (28, 32, 54, 48), math.pi * 1.15, math.pi * 1.85, 5)
    pygame.draw.circle(s6, (255, 245, 170), (36, 26), 6)
    stickers.append(("SMILEY", s6, make_ghost(s6)))

    return stickers


# ---------------------------------------------------------------------------
# Multi-Monitor Screen Capture & Permanent Canvas Stamps
# ---------------------------------------------------------------------------
def capture_desktop(primary_only=False):
    with mss.mss() as sct:
        primary = sct.monitors[1]
        target = primary if primary_only else sct.monitors[0]
        raw = sct.grab(target)
        hud_origin = (
            primary["left"] - target["left"] + 12,
            primary["top"] - target["top"] + 12,
        )
        monitor_count = len(sct.monitors) - 1
        return target, raw.rgb, raw.size, hud_origin, monitor_count


def draw_crack(surface, x, y):
    pygame.draw.circle(surface, (18, 18, 22), (x, y), random.randint(5, 9))
    for _ in range(random.randint(9, 15)):
        angle = random.uniform(0, math.tau)
        cx, cy = float(x), float(y)
        length = random.randint(40, 125)
        steps = random.randint(4, 7)
        for _ in range(steps):
            angle += random.uniform(-0.35, 0.35)
            nx = cx + math.cos(angle) * (length / steps)
            ny = cy + math.sin(angle) * (length / steps)
            pygame.draw.line(surface, (225, 240, 255), (cx, cy), (nx, ny), 2)
            pygame.draw.line(surface, (25, 25, 30), (cx + 1, cy + 1), (nx + 1, ny + 1), 1)
            cx, cy = nx, ny


def draw_bullet_hole(surface, x, y):
    pygame.draw.circle(surface, (85, 85, 90), (x, y), random.randint(6, 9))
    pygame.draw.circle(surface, (14, 14, 17), (x, y), random.randint(3, 5))
    for _ in range(5):
        ang = random.uniform(0, math.tau)
        r = random.randint(8, 17)
        pygame.draw.line(surface, (45, 45, 50), (x, y), (x + math.cos(ang) * r, y + math.sin(ang) * r), 1)


def draw_chainsaw_cut(surface, p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / 6))
    for i in range(steps + 1):
        t = i / steps
        px = int(x1 + (x2 - x1) * t + random.randint(-2, 2))
        py = int(y1 + (y2 - y1) * t + random.randint(-2, 2))
        pygame.draw.circle(surface, (35, 32, 30), (px, py), random.randint(7, 10))
        pygame.draw.circle(surface, (10, 10, 12), (px, py), random.randint(4, 6))
        if random.random() < 0.45:
            ang = random.uniform(0, math.tau)
            pygame.draw.line(
                surface, (70, 65, 60), (px, py),
                (px + int(math.cos(ang) * 12), py + int(math.sin(ang) * 12)), 2
            )


def draw_paint_splat(surface, x, y, color):
    dark = tuple(max(0, c - 45) for c in color)
    pygame.draw.circle(surface, dark, (x + 2, y + 2), random.randint(15, 22))
    pygame.draw.circle(surface, color, (x, y), random.randint(14, 21))
    for _ in range(7):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(8, 22)
        rad = random.randint(5, 13)
        pygame.draw.circle(surface, color, (int(x + math.cos(ang) * dist), int(y + math.sin(ang) * dist)), rad)
    for _ in range(14):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(22, 52)
        rad = random.randint(2, 5)
        pygame.draw.circle(surface, color, (int(x + math.cos(ang) * dist), int(y + math.sin(ang) * dist)), rad)
    pygame.draw.circle(surface, (255, 255, 255), (x - 5, y - 5), 3)


def draw_laser_burn(surface, p1, p2):
    # Outer scorched edge + deep melted core
    pygame.draw.line(surface, (42, 26, 18), p1, p2, 11)
    pygame.draw.line(surface, (14, 12, 14), p1, p2, 6)
    pygame.draw.circle(surface, (42, 26, 18), p2, 6)
    pygame.draw.circle(surface, (14, 12, 14), p2, 3)


def draw_blast_crater(surface, x, y):
    # Translucent outer soot ring
    soot = pygame.Surface((190, 190), pygame.SRCALPHA)
    pygame.draw.circle(soot, (12, 10, 8, 95), (95, 95), 90)
    pygame.draw.circle(soot, (10, 8, 6, 155), (95, 95), 62)
    surface.blit(soot, (x - 95, y - 95))

    # Jagged radial blast streaks & cracks
    for _ in range(18):
        ang = random.uniform(0, math.tau)
        r_end = random.randint(55, 115)
        tx = x + int(math.cos(ang) * r_end)
        ty = y + int(math.sin(ang) * r_end)
        pygame.draw.line(surface, (28, 24, 22), (x, y), (tx, ty), random.randint(2, 5))
        if random.random() < 0.4:
            pygame.draw.line(surface, (180, 195, 215), (x, y), (tx, ty), 1)

    # Charred crater pit
    pygame.draw.circle(surface, (38, 34, 32), (x, y), random.randint(36, 44))
    pygame.draw.circle(surface, (14, 13, 15), (x, y), random.randint(25, 32))
    pygame.draw.circle(surface, (6, 6, 8), (x, y), random.randint(14, 20))


def apply_washer(canvas, original, washer_buf, washer_mask, mx, my, radius):
    d = radius * 2
    ox, oy = mx - radius, my - radius
    w, h = original.get_size()
    dx, dy = max(0, -ox), max(0, -oy)
    sx, sy = max(0, ox), max(0, oy)
    sw = min(d - dx, w - sx)
    sh = min(d - dy, h - sy)
    if sw <= 0 or sh <= 0:
        return
    washer_buf.fill((0, 0, 0, 0))
    washer_buf.blit(original, (dx, dy), area=pygame.Rect(sx, sy, sw, sh))
    washer_buf.blit(washer_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    canvas.blit(washer_buf, (ox, oy))


# ---------------------------------------------------------------------------
# Custom Procedural Tool Cursors
# ---------------------------------------------------------------------------
def draw_cursor(screen, tool, mx, my, active, next_paint, sticker_ghost, tick):
    if tool == 1:  # Hammer
        angle = -0.75 if active else -0.25
        ca, sa = math.cos(angle), math.sin(angle)
        hx, hy = mx + int(ca * sc(24)), my + int(sa * sc(24))
        sh = sc(2)
        pygame.draw.line(screen, (60, 35, 15), (mx + sh, my + sh), (hx + sh, hy + sh), sc(6))
        pygame.draw.line(screen, (165, 110, 55), (mx, my), (hx, hy), sc(5))
        px, py = -sa * sc(12), ca * sc(12)
        p1 = (int(mx - px), int(my - py))
        p2 = (int(mx + px), int(my + py))
        pygame.draw.line(screen, (40, 44, 52), p1, p2, sc(11))
        pygame.draw.line(screen, (180, 190, 205), p1, p2, sc(7))

    elif tool == 2:  # Machine Gun crosshair
        gap = sc(10 if active else 6)
        arm = sc(16)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pygame.draw.line(screen, (0, 0, 0), (mx + dx * gap, my + dy * gap), (mx + dx * arm, my + dy * arm), sc(4))
            pygame.draw.line(screen, (255, 65, 65), (mx + dx * gap, my + dy * gap), (mx + dx * arm, my + dy * arm), sc(2))
        pygame.draw.circle(screen, (255, 220, 80), (mx, my), sc(2))

    elif tool == 3:  # Flamethrower nozzle + pilot light
        pygame.draw.line(screen, (50, 50, 55), (mx + sc(6), my + sc(6)), (mx + sc(26), my + sc(24)), sc(8))
        pygame.draw.line(screen, (210, 90, 30), (mx + sc(12), my + sc(12)), (mx + sc(22), my + sc(20)), sc(5))
        flicker = sc(4 + (tick % 4))
        pygame.draw.circle(screen, (255, 140, 20), (mx, my), flicker + sc(2))
        pygame.draw.circle(screen, (255, 240, 140), (mx, my), max(2, flicker - sc(2)))

    elif tool == 4:  # Chainsaw bar
        jit = sc(2)
        jx = random.randint(-jit, jit) if active else 0
        jy = random.randint(-jit, jit) if active else 0
        pygame.draw.line(screen, (220, 140, 20), (mx + sc(16) + jx, my + sc(16) + jy), (mx + sc(28) + jx, my + sc(28) + jy), sc(12))
        pygame.draw.line(screen, (40, 40, 45), (mx + jx, my + jy), (mx + sc(18) + jx, my + sc(18) + jy), sc(10))
        pygame.draw.line(screen, (190, 195, 205), (mx + jx, my + jy), (mx + sc(16) + jx, my + sc(16) + jy), sc(5))
        pygame.draw.circle(screen, (235, 235, 240), (mx + jx, my + jy), sc(4), sc(2))

    elif tool == 5:  # Paintball reticle
        pygame.draw.circle(screen, (0, 0, 0), (mx, my), sc(13), sc(4))
        pygame.draw.circle(screen, next_paint, (mx, my), sc(13), sc(2))
        pygame.draw.circle(screen, next_paint, (mx, my), sc(4))

    elif tool == 6:  # Termite dropper
        pygame.draw.circle(screen, (0, 0, 0), (mx, my), sc(12), sc(3))
        pygame.draw.circle(screen, (190, 115, 55), (mx, my), sc(12), 1)
        pygame.draw.circle(screen, (150, 75, 30), (mx, my), sc(4))

    elif tool == 7:  # Washer sponge ring
        pygame.draw.circle(screen, (0, 0, 0), (mx, my), sc(32), sc(3))
        pygame.draw.circle(screen, (110, 225, 255), (mx, my), sc(32), sc(2))
        pygame.draw.circle(screen, (255, 255, 255), (mx - sc(10), my - sc(10)), sc(4), 1)

    elif tool == 8:  # Translucent sticker preview (kept 1:1 with stamped size)
        rect = sticker_ghost.get_rect(center=(mx, my))
        screen.blit(sticker_ghost, rect.topleft)
        pygame.draw.circle(screen, (255, 255, 255), (mx, my), sc(3), 1)

    elif tool == 9:  # Laser emitter reticle
        r = sc(15 if active else 12)
        pygame.draw.circle(screen, (0, 0, 0), (mx, my), r, sc(4))
        pygame.draw.circle(screen, (255, 55, 85) if active else (0, 235, 255), (mx, my), r, sc(2))
        if active:
            pygame.draw.circle(screen, (255, 90, 40), (mx, my), sc(9))
            pygame.draw.circle(screen, (255, 255, 230), (mx, my), sc(5))
        else:
            pygame.draw.circle(screen, (0, 235, 255), (mx, my), sc(3))

    elif tool == 10:  # Time Bomb cursor
        pygame.draw.circle(screen, (255, 255, 255), (mx, my), sc(14), sc(2))
        pygame.draw.circle(screen, (32, 34, 40), (mx, my), sc(12))
        pygame.draw.circle(screen, (85, 90, 100), (mx - sc(4), my - sc(4)), sc(3))
        pygame.draw.line(screen, (180, 150, 95), (mx + sc(4), my - sc(11)), (mx + sc(12), my - sc(19)), sc(2))
        spark_col = (255, 220, 70) if (tick // 3) % 2 == 0 else (255, 95, 30)
        pygame.draw.circle(screen, spark_col, (mx + sc(12), my - sc(19)), sc(3))


# ---------------------------------------------------------------------------
# Main 60 FPS Loop
# ---------------------------------------------------------------------------
def main():
    primary_only = "--primary" in sys.argv
    target, rgb_bytes, size, hud_origin, monitor_count = capture_desktop(primary_only=primary_only)

    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{target['left']},{target['top']}"

    pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode(size, pygame.NOFRAME)
    pygame.display.set_caption("Desktop Destroyer")
    pygame.mouse.set_visible(False)

    original = pygame.image.frombuffer(rgb_bytes, size, "RGB").convert()
    canvas = original.copy()
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 15, bold=True)
    sounds = create_sound_bank()
    stickers = create_stickers()

    scorch = pygame.Surface((52, 52), pygame.SRCALPHA)
    pygame.draw.circle(scorch, (10, 8, 6, 16), (26, 26), 26)
    pygame.draw.circle(scorch, (5, 4, 3, 28), (26, 26), 15)

    washer_radius = sc(32)
    washer_buf = pygame.Surface((washer_radius * 2, washer_radius * 2), pygame.SRCALPHA)
    washer_mask = pygame.Surface((washer_radius * 2, washer_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(washer_mask, (255, 255, 255, 255), (washer_radius, washer_radius), washer_radius)

    tool = 1
    sticker_idx = 0
    muted = False
    show_hud = True
    next_paint = random.choice(PAINT_COLORS)
    particles = []     # [x, y, vx, vy, life, color, radius, gravity]
    termites = []      # [x, y, angle]
    bombs = []         # [x, y, fuse_timer]
    laser_trails = []  # [p1, p2, life]
    shake_timer = 0.0
    shake_amp = 5
    hammer_anim = 0.0
    fire_cooldown = 0.0
    loop_playing = None
    prev_mouse = None
    tick = 0

    def play_sfx(name):
        if not muted and name in sounds:
            sounds[name].play()

    def stop_loop():
        nonlocal loop_playing
        if loop_playing and loop_playing in sounds:
            sounds[loop_playing].stop()
        loop_playing = None

    def trigger_shake(duration, amp=5):
        nonlocal shake_timer, shake_amp
        shake_timer = max(shake_timer, duration)
        shake_amp = max(shake_amp, amp)

    tool_names = {
        1: "Hammer", 2: "Machine Gun", 3: "Flamethrower", 4: "Chainsaw",
        5: "Paintball", 6: "Termites", 7: "Washer", 8: "Stamps",
        9: "Laser", 10: "Time Bomb",
    }

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        tick += 1
        fire_cooldown = max(0.0, fire_cooldown - dt)
        hammer_anim = max(0.0, hammer_anim - dt)
        if shake_timer > 0:
            shake_timer = max(0.0, shake_timer - dt)
            if shake_timer == 0.0:
                shake_amp = 5

        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    canvas = original.copy()
                    particles.clear()
                    termites.clear()
                    bombs.clear()
                    laser_trails.clear()
                    play_sfx("wash")
                elif event.key == pygame.K_h:
                    show_hud = not show_hud
                elif event.key == pygame.K_m:
                    muted = not muted
                    if muted:
                        stop_loop()
                elif event.key == pygame.K_q and tool == 8:
                    sticker_idx = (sticker_idx - 1) % len(stickers)
                elif event.key == pygame.K_e and tool == 8:
                    sticker_idx = (sticker_idx + 1) % len(stickers)
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    tool = event.key - pygame.K_0
                    stop_loop()
                elif event.key == pygame.K_0:
                    tool = 10
                    stop_loop()
            elif event.type == pygame.MOUSEWHEEL:
                tool = ((tool - 1 - event.y) % 10) + 1
                stop_loop()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3 and tool == 8:
                    sticker_idx = (sticker_idx + 1) % len(stickers)
                elif event.button == 1:
                    if tool == 1:  # Hammer
                        draw_crack(canvas, mx, my)
                        trigger_shake(0.14, 6)
                        hammer_anim = 0.12
                        play_sfx("hammer")
                        for _ in range(20):
                            ang = random.uniform(0, math.tau)
                            spd = random.uniform(80, 340)
                            particles.append([
                                mx, my, math.cos(ang) * spd, math.sin(ang) * spd - 90,
                                random.uniform(0.3, 0.7), (215, 235, 255), random.randint(2, 4), 650
                            ])
                    elif tool == 5:  # Paintball
                        draw_paint_splat(canvas, mx, my, next_paint)
                        play_sfx("paintball")
                        for _ in range(14):
                            ang = random.uniform(0, math.tau)
                            spd = random.uniform(70, 260)
                            particles.append([
                                mx, my, math.cos(ang) * spd, math.sin(ang) * spd - 50,
                                random.uniform(0.2, 0.45), next_paint, random.randint(2, 5), 420
                            ])
                        next_paint = random.choice(PAINT_COLORS)
                    elif tool == 6:  # Termites
                        play_sfx("termite")
                        for _ in range(6):
                            if len(termites) < 120:
                                termites.append([float(mx), float(my), random.uniform(0, math.tau)])
                    elif tool == 8:  # Stamp / Sticker
                        _, sticker_surf, _ = stickers[sticker_idx]
                        rotated = pygame.transform.rotozoom(sticker_surf, random.uniform(-14, 14), 1.0)
                        rect = rotated.get_rect(center=(mx, my))
                        canvas.blit(rotated, rect.topleft)
                        trigger_shake(0.06, 3)
                        play_sfx("stamp")
                    elif tool == 10:  # Time Bomb
                        if len(bombs) < 25:
                            bombs.append([mx, my, 1.15])
                            play_sfx("fuse")

        mouse_down = pygame.mouse.get_pressed()[0]

        if mouse_down:
            if tool == 2 and fire_cooldown <= 0.0:  # Machine Gun
                fire_cooldown = 0.075
                jx, jy = mx + random.randint(-12, 12), my + random.randint(-12, 12)
                draw_bullet_hole(canvas, jx, jy)
                trigger_shake(0.04, 3)
                play_sfx("gun")
                for _ in range(5):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(70, 230)
                    particles.append([jx, jy, math.cos(ang) * spd, math.sin(ang) * spd,
                                      random.uniform(0.08, 0.2), (255, 210, 90), 2, 220])
                particles.append([
                    mx + 8, my + 4, random.uniform(110, 200), random.uniform(-220, -130),
                    0.75, (235, 195, 65), 3, 750
                ])

            elif tool == 3:  # Flamethrower
                if loop_playing != "fire" and not muted and "fire" in sounds:
                    stop_loop()
                    sounds["fire"].play(-1)
                    loop_playing = "fire"
                canvas.blit(scorch, (mx - 26, my - 26))
                for _ in range(4):
                    particles.append([
                        mx + random.randint(-9, 9), my + random.randint(-9, 9),
                        random.uniform(-45, 45), random.uniform(-170, -65),
                        random.uniform(0.25, 0.5),
                        random.choice([(255, 85, 20), (255, 170, 30), (255, 235, 110)]),
                        random.randint(4, 9), -45
                    ])

            elif tool == 4:  # Chainsaw
                if loop_playing != "chainsaw" and not muted and "chainsaw" in sounds:
                    stop_loop()
                    sounds["chainsaw"].play(-1)
                    loop_playing = "chainsaw"
                trigger_shake(0.05, 4)
                start_pt = prev_mouse if prev_mouse is not None else (mx, my)
                draw_chainsaw_cut(canvas, start_pt, (mx, my))
                for _ in range(4):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(90, 280)
                    col = random.choice([(255, 200, 70), (255, 130, 30), (90, 85, 80)])
                    particles.append([mx, my, math.cos(ang) * spd, math.sin(ang) * spd - 60,
                                      random.uniform(0.15, 0.35), col, random.randint(2, 3), 500])

            elif tool == 7:  # Washer
                apply_washer(canvas, original, washer_buf, washer_mask, mx, my, washer_radius)
                if tick % 3 == 0:
                    particles.append([
                        mx + random.randint(-20, 20), my + random.randint(-20, 20),
                        random.uniform(-30, 30), random.uniform(-70, -25),
                        random.uniform(0.35, 0.65), (180, 240, 255), random.randint(3, 6), -30
                    ])

            elif tool == 9:  # Laser Beam
                if loop_playing != "laser" and not muted and "laser" in sounds:
                    stop_loop()
                    sounds["laser"].play(-1)
                    loop_playing = "laser"
                start_pt = prev_mouse if prev_mouse is not None else (mx, my)
                draw_laser_burn(canvas, start_pt, (mx, my))
                laser_trails.append([start_pt, (mx, my), 0.45])
                if len(laser_trails) > 90:
                    laser_trails = laser_trails[-90:]
                for _ in range(3):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(80, 260)
                    col = random.choice([(255, 255, 210), (255, 145, 35), (255, 55, 80)])
                    particles.append([
                        mx, my, math.cos(ang) * spd, math.sin(ang) * spd - 40,
                        random.uniform(0.12, 0.3), col, random.randint(2, 3), 380
                    ])

            prev_mouse = (mx, my)
        else:
            prev_mouse = None
            stop_loop()

        # Update cooling laser glow trails
        alive_trails = []
        for seg in laser_trails:
            seg[2] -= dt
            if seg[2] > 0:
                alive_trails.append(seg)
        laser_trails = alive_trails

        # Update armed bombs
        active_bombs = []
        for b in bombs:
            b[2] -= dt
            if b[2] > 0:
                active_bombs.append(b)
                if tick % 2 == 0:
                    particles.append([
                        b[0] + 10, b[1] - 18, random.uniform(-55, 55), random.uniform(-110, -40),
                        random.uniform(0.12, 0.25), random.choice([(255, 235, 90), (255, 110, 30)]), 2, 260
                    ])
            else:
                bx, by = b[0], b[1]
                draw_blast_crater(canvas, bx, by)
                trigger_shake(0.28, 14)
                play_sfx("explosion")
                for _ in range(42):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(70, 440)
                    col = random.choice([
                        (255, 240, 140), (255, 150, 30), (235, 65, 25), (80, 75, 72), (45, 42, 40)
                    ])
                    particles.append([
                        bx, by, math.cos(ang) * spd, math.sin(ang) * spd - 70,
                        random.uniform(0.25, 0.75), col, random.randint(3, 9), 420
                    ])
        bombs = active_bombs

        # Update termites
        w, h = size
        for t in termites:
            t[2] += random.uniform(-0.35, 0.35)
            t[0] = (t[0] + math.cos(t[2]) * 95 * dt) % w
            t[1] = (t[1] + math.sin(t[2]) * 95 * dt) % h
            pygame.draw.circle(canvas, (12, 12, 14), (int(t[0]), int(t[1])), 3)

        # Update particles
        if len(particles) > 500:
            particles = particles[-500:]
        alive = []
        for p in particles:
            p[4] -= dt
            if p[4] > 0:
                p[3] += p[7] * dt
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                alive.append(p)
        particles = alive

        # Render frame
        ox = random.randint(-shake_amp, shake_amp) if shake_timer > 0 else 0
        oy = random.randint(-shake_amp, shake_amp) if shake_timer > 0 else 0
        screen.fill((0, 0, 0))
        screen.blit(canvas, (ox, oy))

        # Render cooling molten laser trails
        for p1, p2, life in laser_trails:
            heat = min(1.0, life / 0.45)
            glow_col = (255, int(190 * heat), int(80 * heat * heat))
            q1 = (p1[0] + ox, p1[1] + oy)
            q2 = (p2[0] + ox, p2[1] + oy)
            pygame.draw.line(screen, glow_col, q1, q2, max(2, int(6 * heat)))
            if heat > 0.55:
                pygame.draw.line(screen, (255, 255, 220), q1, q2, 2)

        # Render armed bombs
        for bx, by, fuse in bombs:
            px, py = bx + ox, by + oy
            pygame.draw.circle(screen, (20, 20, 24), (px + 2, py + 3), 15)
            pygame.draw.circle(screen, (38, 40, 48), (px, py), 14)
            pygame.draw.circle(screen, (90, 95, 108), (px - 4, py - 4), 4)
            pygame.draw.line(screen, (185, 155, 100), (px + 4, py - 12), (px + 10, py - 19), 2)
            blink_rate = 18 if fuse < 0.4 else 8
            if int(fuse * blink_rate) % 2 == 0:
                pygame.draw.circle(screen, (255, 45, 45), (px, py + 2), 4)

        for t in termites:
            pygame.draw.circle(screen, (155, 78, 32), (int(t[0] + ox), int(t[1] + oy)), 3)

        for p in particles:
            pygame.draw.circle(screen, p[5], (int(p[0] + ox), int(p[1] + oy)), p[6])

        if show_hud:
            mute_tag = "MUTED" if muted else "SFX ON"
            mon_tag = "1 Mon" if primary_only else f"{monitor_count} Mon"
            key_label = "0" if tool == 10 else str(tool)
            extra = f" ({stickers[sticker_idx][0]} - RClick/Q/E)" if tool == 8 else ""
            hud_text = (
                f"[{key_label}:{tool_names[tool]}{extra}]  1-0/Scroll:Tools  R:Reset  "
                f"M:{mute_tag}  H:Hide  ESC:Quit  [{mon_tag} | {int(clock.get_fps())} FPS]"
            )
            label = font.render(hud_text, True, (240, 240, 240))
            bg = pygame.Surface((label.get_width() + 16, label.get_height() + 10), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 175))
            hx, hy = hud_origin
            screen.blit(bg, (hx, hy))
            screen.blit(label, (hx + 8, hy + 5))

        draw_cursor(screen, tool, mx, my, mouse_down or hammer_anim > 0, next_paint, stickers[sticker_idx][2], tick)
        pygame.display.flip()

    stop_loop()
    pygame.quit()


if __name__ == "__main__":
    main()
