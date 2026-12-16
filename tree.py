#!/usr/bin/env python3
"""
HaleHound 3D ASCII Christmas Tree (Terminal Screensaver)
Zero-dependency Python 3 + 24-bit ANSI truecolor 3D rotating spruce.

Usage:
    python3 tree.py [--fps 30] [--speed 1.0] [--no-snow] [--no-banner]

Controls:
    Space   Trigger a light wave up the tree
    r       Replay the bottom-up build animation
    q       Quit
"""

import argparse
import math
import os
import random
import select
import shutil
import signal
import sys
import time

IS_WINDOWS = os.name == "nt"
if not IS_WINDOWS:
    import termios
    import tty

BANNER = [
    " ██░ ██  ▄▄▄       ██▓    ▓█████  ██░ ██  ▒█████   █    ██  ███▄    █ ▓█████▄ ",
    "▓██░ ██▒▒████▄    ▓██▒    ▓█   ▀ ▓██░ ██▒▒██▒  ██▒ ██  ▓██▒ ██ ▀█   █ ▒██▀ ██▌",
    "▒██▀▀██░▒██  ▀█▄  ▒██░    ▒███   ▒██▀▀██░▒██░  ██▒▓██  ▒██░▓██  ▀█ ██▒░██   █▌",
    "░▓█ ░██ ░██▄▄▄▄██ ▒██░    ▒▓█  ▄ ░▓█ ░██ ▒██   ██░▓▓█  ░██░▓██▒  ▐▌██▒░▓█▄   ▌",
    "░▓█▒░██▓ ▓█   ▓██▒░██████▒░▒████▒░▓█▒░██▓░ ████▓▒░▒▒█████▓ ▒██░   ▓██░░▒████▓ ",
    " ▒ ░░▒░▒ ▒▒   ▓▒█░░ ▒░▓  ░░░ ▒░ ░ ▒ ░░▒░▒░ ▒░▒░▒░ ░▒▓▒ ▒ ▒ ░ ▒░   ▒ ▒  ▒▒▓  ▒ ",
]

LIGHT_COLORS = [
    (255, 62, 78),    # ruby
    (255, 214, 92),   # warm gold
    (68, 255, 136),   # emerald
    (92, 224, 255),   # ice cyan
    (255, 118, 214),  # magenta
    (255, 154, 62),   # amber
]

GIFT_STYLES = [
    ((225, 36, 56), (255, 220, 96)),   # red wrap + gold ribbon
    ((32, 176, 88), (255, 62, 82)),    # green wrap + red ribbon
    ((242, 188, 56), (225, 38, 56)),   # gold wrap + red ribbon
    ((226, 232, 240), (228, 42, 62)),  # white wrap + red ribbon
    ((186, 62, 228), (255, 224, 118)), # violet wrap + gold ribbon
]


def enable_windows_ansi():
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def build_tree_geometry():
    rng = random.Random(20261225)
    points = []

    # Trunk
    for _ in range(90):
        y = rng.uniform(-1.02, -0.78)
        ang = rng.uniform(0.0, math.tau)
        rad = rng.uniform(0.04, 0.11)
        points.append({
            "x": math.cos(ang) * rad,
            "y": y,
            "z": math.sin(ang) * rad,
            "ch": rng.choice("|#H"),
            "kind": "trunk",
            "rgb": (122, 76, 44),
            "phase": rng.uniform(0.0, math.tau),
        })

    # 7 drooping bough tiers for the spruce silhouette
    tiers = 7
    for ti in range(tiers):
        t0 = ti / tiers
        t1 = (ti + 1) / tiers
        y_top = 0.88 - t0 * 1.62
        y_bot = 0.88 - t1 * 1.62
        r_top = 0.04 + (t0 ** 0.92) * 0.62
        r_bot = 0.14 + (t1 ** 0.90) * 0.86
        count = int(170 + ti * 52)
        for _ in range(count):
            u = rng.random()
            y = y_top + (y_bot - y_top) * u
            base_r = r_top + (r_bot - r_top) * (u ** 0.85)
            ang = rng.uniform(0.0, math.tau)
            lobe = 1.0 + 0.14 * math.sin(ang * (5 + (ti % 3)) + ti * 1.3)
            shell = rng.uniform(0.55, 1.0)
            rad = base_r * lobe * shell
            droop = -0.055 * (rad ** 1.4)
            is_tip = shell > 0.90 and rng.random() < 0.22
            if is_tip:
                ch = rng.choice("*^~+")
                rgb = (186, 232, 214)
            else:
                ch = rng.choice("#*+^/\\~=")
                g_val = int(115 + shell * 105 + rng.uniform(-18, 22))
                rgb = (
                    int(18 + shell * 28),
                    max(65, min(245, g_val)),
                    int(38 + shell * 46),
                )
            points.append({
                "x": math.cos(ang) * rad,
                "y": y + droop,
                "z": math.sin(ang) * rad,
                "ch": ch,
                "kind": "needle",
                "rgb": rgb,
                "phase": rng.uniform(0.0, math.tau),
            })

    # Dual spiral garland / tinsel
    for strand in range(2):
        steps = 220
        for i in range(steps):
            t = i / (steps - 1)
            y = 0.80 - t * 1.50
            rad = (0.08 + (t ** 0.90) * 0.84) * 1.03
            ang = t * math.tau * 5.2 + strand * math.pi
            sag = -0.025 * abs(math.sin(ang * 3.0))
            rgb = (255, 218, 108) if strand == 0 else (218, 234, 255)
            points.append({
                "x": math.cos(ang) * rad,
                "y": y + sag,
                "z": math.sin(ang) * rad,
                "ch": "~" if i % 2 == 0 else "*",
                "kind": "tinsel",
                "rgb": rgb,
                "phase": t * 12.0 + strand * 2.0,
            })

    # Twinkling multi-color fairy lights
    for _ in range(185):
        t = rng.random() ** 0.72
        y = 0.82 - t * 1.54
        rad = (0.09 + (t ** 0.90) * 0.85) * rng.uniform(0.92, 1.07)
        ang = rng.uniform(0.0, math.tau)
        points.append({
            "x": math.cos(ang) * rad,
            "y": y,
            "z": math.sin(ang) * rad,
            "ch": rng.choice("@*o+"),
            "kind": "light",
            "rgb": rng.choice(LIGHT_COLORS),
            "phase": rng.uniform(0.0, math.tau),
            "freq": rng.uniform(2.2, 5.4),
        })

    # Specular glass ornaments
    for _ in range(36):
        t = rng.uniform(0.18, 0.96)
        y = 0.82 - t * 1.52
        rad = (0.09 + (t ** 0.90) * 0.85) * 1.05
        ang = rng.uniform(0.0, math.tau)
        points.append({
            "x": math.cos(ang) * rad,
            "y": y,
            "z": math.sin(ang) * rad,
            "ch": "O",
            "kind": "ornament",
            "rgb": rng.choice(LIGHT_COLORS),
            "phase": rng.uniform(0.0, math.tau),
        })

    # Wrapped 3D gifts around the base
    gift_specs = [
        (-0.56, 0.36, 0.24, 0.20, 0.22, 0),
        (-0.22, 0.56, 0.22, 0.18, 0.20, 1),
        (0.24, 0.52, 0.25, 0.21, 0.22, 2),
        (0.58, 0.28, 0.22, 0.17, 0.20, 3),
        (0.02, -0.54, 0.24, 0.19, 0.22, 4),
    ]
    for gx, gz, gw, gh, gd, si in gift_specs:
        body_rgb, rib_rgb = GIFT_STYLES[si]
        for ix in range(5):
            for iy in range(4):
                for iz in range(5):
                    if 0 < ix < 4 and 0 < iy < 3 and 0 < iz < 4:
                        continue
                    px = gx + (ix / 4.0 - 0.5) * gw
                    py = -1.00 + (iy / 3.0) * gh
                    pz = gz + (iz / 4.0 - 0.5) * gd
                    is_rib = (ix == 2) or (iz == 2) or (iy == 3 and (ix == 2 or iz == 2))
                    points.append({
                        "x": px,
                        "y": py,
                        "z": pz,
                        "ch": "+" if is_rib else "#",
                        "kind": "gift",
                        "rgb": rib_rgb if is_rib else body_rgb,
                        "phase": si * 1.1,
                    })

    # Glowing golden star topper
    for i in range(28):
        ang = (i / 28.0) * math.tau
        ray = 0.13 if i % 2 == 0 else 0.055
        points.append({
            "x": math.cos(ang) * ray,
            "y": 0.96 + math.sin(ang) * ray,
            "z": math.sin(ang * 2.0) * 0.03,
            "ch": "*" if i % 2 == 0 else "+",
            "kind": "star",
            "rgb": (255, 240, 148),
            "phase": i * 0.4,
        })
    points.append({
        "x": 0.0, "y": 0.96, "z": 0.0,
        "ch": "@", "kind": "star", "rgb": (255, 255, 224), "phase": 0.0,
    })

    # Rising stardust halo
    for _ in range(45):
        points.append({
            "x": 0.0, "y": 0.0, "z": 0.0,
            "ch": rng.choice(".*+"),
            "kind": "dust",
            "rgb": rng.choice([(255, 232, 140), (140, 248, 255), (255, 130, 165)]),
            "phase": rng.uniform(0.0, math.tau),
            "seed": rng.random(),
        })

    return points


def read_key_nonblocking():
    if IS_WINDOWS:
        import msvcrt
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            return ch
        return None
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None


def main():
    parser = argparse.ArgumentParser(description="HaleHound 3D ASCII Christmas Tree terminal screensaver")
    parser.add_argument("--fps", type=float, default=30.0, help="Target frame rate (default: 30)")
    parser.add_argument("--speed", type=float, default=1.0, help="Rotation speed multiplier (default: 1.0)")
    parser.add_argument("--no-snow", action="store_true", help="Disable falling snow")
    parser.add_argument("--no-banner", action="store_true", help="Hide top ASCII banner")
    args = parser.parse_args()

    enable_windows_ansi()
    points = build_tree_geometry()
    rng = random.Random()

    snow = [
        [rng.random(), rng.random(), rng.uniform(0.06, 0.20), rng.uniform(-0.04, 0.04), rng.choice(".*+")]
        for _ in range(75)
    ]

    old_term = None
    if not IS_WINDOWS and sys.stdin.isatty():
        old_term = termios.tcgetattr(sys.stdin.fileno())
        tty.setcbreak(sys.stdin.fileno())

    running = True

    def stop_handler(_sig, _frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)

    sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    t0 = time.monotonic()
    last = t0
    angle = 0.0
    build_start = t0
    wave_start = -10.0
    frame_dt = 1.0 / max(5.0, args.fps)

    try:
        while running:
            now = time.monotonic()
            dt = min(0.1, max(0.001, now - last))
            last = now
            t = now - t0
            angle += dt * 0.65 * args.speed

            key = read_key_nonblocking()
            if key in ("q", "Q", "\x03", "\x1b"):
                break
            elif key == " ":
                wave_start = now
            elif key in ("r", "R"):
                build_start = now

            cols, rows = shutil.get_terminal_size((100, 36))
            cols = max(40, cols)
            rows = max(18, rows)

            # Framebuffer: character, z-depth, rgb tuple
            chars = [" "] * (cols * rows)
            zbuf = [-1e9] * (cols * rows)
            rgbs = [None] * (cols * rows)

            # Falling snow background
            if not args.no_snow:
                for flake in snow:
                    flake[1] += flake[2] * dt
                    flake[0] += (flake[3] + 0.015 * math.sin(t + flake[1] * 6.0)) * dt
                    if flake[1] >= 1.0:
                        flake[1] -= 1.0
                        flake[0] = rng.random()
                    flake[0] %= 1.0
                    sx = int(flake[0] * (cols - 1))
                    sy = int(flake[1] * (rows - 2))
                    idx = sy * cols + sx
                    chars[idx] = flake[4]
                    zbuf[idx] = -5.0
                    rgbs[idx] = (145, 172, 198)

            # Optional Bloody HALEHOUND header
            top_pad = 1
            if not args.no_banner and cols >= len(BANNER[0]) + 2 and rows >= 26:
                bx0 = (cols - len(BANNER[0])) // 2
                for bi, line in enumerate(BANNER):
                    grad = bi / max(1, len(BANNER) - 1)
                    if grad < 0.45:
                        br, bg, bb = 38, 224, 118
                    elif grad < 0.72:
                        br, bg, bb = 232, 64, 78
                    else:
                        br, bg, bb = 200, 26, 44
                    for ci, ch in enumerate(line):
                        if ch != " ":
                            idx = (1 + bi) * cols + (bx0 + ci)
                            chars[idx] = ch
                            zbuf[idx] = 8.0
                            rgbs[idx] = (br, bg, bb)
                top_pad = len(BANNER) + 2

            # Tree projection viewport
            usable_h = max(10, rows - top_pad - 2)
            scale_y = usable_h * 0.47
            scale_x = min(cols * 0.42, scale_y * 2.05)  # account for ~2:1 terminal cell aspect
            cx = cols * 0.5
            cy = top_pad + usable_h * 0.52

            cos_a = math.cos(angle)
            sin_a = math.sin(angle)
            build_p = min(1.0, (now - build_start) / 2.2)
            build_y_max = -1.10 + build_p * 2.25

            wave_age = now - wave_start
            wave_active = 0.0 <= wave_age <= 1.6
            wave_y = -1.10 + (wave_age / 1.6) * 2.30

            for pt in points:
                kind = pt["kind"]
                if kind == "dust":
                    cyc = (pt["seed"] + t * 0.18) % 1.0
                    py = -0.95 + cyc * 1.95
                    ang = pt["phase"] + t * 1.6 + cyc * 6.0
                    rad = 0.16 + (1.0 - cyc) * 0.92
                    px = math.cos(ang) * rad
                    pz = math.sin(ang) * rad
                else:
                    px, py, pz = pt["x"], pt["y"], pt["z"]

                if py > build_y_max:
                    continue

                rx = px * cos_a - pz * sin_a
                rz = px * sin_a + pz * cos_a
                ry = py

                # Perspective projection
                cam_z = 3.2 - rz
                if cam_z <= 0.4:
                    continue
                persp = 2.65 / cam_z
                sx = int(round(cx + rx * scale_x * persp))
                sy = int(round(cy - ry * scale_y * persp))
                if not (0 <= sx < cols and top_pad <= sy < rows - 1):
                    continue

                idx = sy * cols + sx
                if rz < zbuf[idx]:
                    continue

                r0, g0, b0 = pt["rgb"]
                depth_shade = max(0.35, min(1.18, 0.72 + rz * 0.42))
                ch = pt["ch"]

                if kind == "light":
                    tw = 0.45 + 0.55 * math.sin(t * pt["freq"] + pt["phase"])
                    boost = 0.55 + tw * 0.85
                    r = min(255, int(r0 * boost))
                    g = min(255, int(g0 * boost))
                    b = min(255, int(b0 * boost))
                    if tw > 0.86:
                        ch = "@"
                elif kind == "star":
                    tw = 0.78 + 0.28 * math.sin(t * 5.0 + pt["phase"])
                    r = min(255, int(r0 * tw))
                    g = min(255, int(g0 * tw))
                    b = min(255, int(b0 * tw))
                elif kind == "tinsel":
                    shimmer = 0.65 + 0.45 * math.sin(t * 4.2 + pt["phase"] + rz * 2.5)
                    r = min(255, int(r0 * depth_shade * shimmer))
                    g = min(255, int(g0 * depth_shade * shimmer))
                    b = min(255, int(b0 * depth_shade * shimmer))
                else:
                    r = min(255, int(r0 * depth_shade))
                    g = min(255, int(g0 * depth_shade))
                    b = min(255, int(b0 * depth_shade))

                if wave_active:
                    wd = abs(py - wave_y)
                    if wd < 0.22:
                        glow = 1.0 - wd / 0.22
                        r = min(255, int(r + (255 - r) * glow * 0.85))
                        g = min(255, int(g + (245 - g) * glow * 0.85))
                        b = min(255, int(b + (210 - b) * glow * 0.85))
                        if glow > 0.55:
                            ch = "*"

                zbuf[idx] = rz
                chars[idx] = ch
                rgbs[idx] = (r, g, b)

            # Footer status bar
            footer = f" HaleHound™ 3D ASCII TREE  |  rot {(math.degrees(angle) % 360):5.1f} deg  |  [Space] wave  [r] replay  [q] quit "
            footer = footer[:cols].center(cols)
            y_foot = rows - 1
            for ci, ch in enumerate(footer):
                idx = y_foot * cols + ci
                chars[idx] = ch
                rgbs[idx] = (128, 152, 142)

            # Emit entire frame in one write with color run-length compression
            out = ["\x1b[H"]
            last_rgb = None
            for row in range(rows):
                base = row * cols
                for col in range(cols):
                    idx = base + col
                    c = chars[idx]
                    rgb = rgbs[idx]
                    if c == " ":
                        if last_rgb is not None:
                            out.append("\x1b[0m")
                            last_rgb = None
                        out.append(" ")
                    else:
                        if rgb != last_rgb:
                            out.append(f"\x1b[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m")
                            last_rgb = rgb
                        out.append(c)
                if row < rows - 1:
                    out.append("\n")
            out.append("\x1b[0m")
            sys.stdout.write("".join(out))
            sys.stdout.flush()

            elapsed = time.monotonic() - now
            sleep_for = frame_dt - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)
    finally:
        if old_term is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_term)
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[?1049l")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
