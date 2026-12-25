import os
import shutil
import sys
import time
import mss
from PIL import Image, ImageChops, ImageStat

RAMP = " .:-=+*#%@"
TARGET_FPS = 15
MOTION_THRESHOLD = 18.0  # Lower = more sensitive to movement

# Enable ANSI colors on Windows terminals cleanly
if os.name == "nt":
    os.system("")

def render_frame(sct, monitor, cols, rows, prev_gray):
    raw = sct.grab(monitor)
    rgb = Image.frombytes("RGB", raw.size, raw.rgb)

    # Fit terminal dimensions (characters are ~2x taller than wide)
    small_rgb = rgb.resize((cols, rows))
    small_gray = small_rgb.convert("L")

    # Simple motion detection against previous frame
    motion = 0.0
    if prev_gray is not None and prev_gray.size == small_gray.size:
        diff = ImageChops.difference(prev_gray, small_gray)
        motion = ImageStat.Stat(diff).mean[0]

    px_rgb = small_rgb.load()
    px_gray = small_gray.load()
    ramp_max = len(RAMP) - 1

    out = []
    for y in range(rows):
        row = []
        for x in range(cols):
            r, g, b = px_rgb[x, y]
            lum = px_gray[x, y]
            ch = RAMP[lum * ramp_max // 255]
            row.append(f"\x1b[38;2;{r};{g};{b}m{ch}")
        out.append("".join(row))

    status = "MOTION!" if motion > MOTION_THRESHOLD else "quiet"
    hud = f"\x1b[0m\x1b[1;37m Live ASCII | {cols}x{rows} | diff: {motion:4.1f} [{status}] | Ctrl+C to quit "
    return "\x1b[H" + "\n".join(out) + "\n" + hud, small_gray

def main():
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # Primary screen
        prev_gray = None
        frame_time = 1.0 / TARGET_FPS

        # Hide cursor & clear screen
        sys.stdout.write("\x1b[?25l\x1b[2J")
        sys.stdout.flush()

        try:
            while True:
                t0 = time.perf_counter()
                term = shutil.get_terminal_size((100, 32))
                cols = max(20, term.columns)
                rows = max(10, term.lines - 2)  # Leave room for HUD line

                frame, prev_gray = render_frame(sct, monitor, cols, rows, prev_gray)
                sys.stdout.write(frame)
                sys.stdout.flush()

                elapsed = time.perf_counter() - t0
                if elapsed < frame_time:
                    time.sleep(frame_time - elapsed)
        except KeyboardInterrupt:
            pass
        finally:
            # Restore terminal cursor and colors
            sys.stdout.write("\x1b[0m\x1b[?25h\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
    