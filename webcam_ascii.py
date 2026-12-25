import os
import shutil
import sys
import time
import cv2

RAMP = " .:-=+*#%@"
TARGET_FPS = 20
MOTION_THRESHOLD = 14.0

if os.name == "nt":
    os.system("")

def main():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
    if not cap.isOpened():
        print("Couldn't open webcam (index 0). Close Zoom/Discord/Camera app and retry.")
        return

    prev_small = None
    last_snap = 0.0
    frame_time = 1.0 / TARGET_FPS
    ramp_max = len(RAMP) - 1

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    try:
        while True:
            t0 = time.perf_counter()
            ok, frame = cap.read()
            if not ok:
                continue

            # Mirror like a normal webcam
            frame = cv2.flip(frame, 1)

            term = shutil.get_terminal_size((100, 32))
            cols = max(24, term.columns)
            rows = max(10, term.lines - 2)

            small_bgr = cv2.resize(frame, (cols, rows), interpolation=cv2.INTER_AREA)
            small_gray = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2GRAY)

            motion = 0.0
            if prev_small is not None and prev_small.shape == small_gray.shape:
                diff = cv2.absdiff(prev_small, small_gray)
                motion = float(diff.mean())
            prev_small = small_gray

            # Save a snapshot on big movement (max once every 3s)
            snapped = ""
            now = time.time()
            if motion > MOTION_THRESHOLD and (now - last_snap) > 3.0:
                fname = f"cam_snap_{int(now)}.png"
                cv2.imwrite(fname, frame)
                last_snap = now
                snapped = f" | SAVED {fname}"

            lines = []
            for y in range(rows):
                row_bgr = small_bgr[y]
                row_gray = small_gray[y]
                chars = [
                    f"\x1b[38;2;{int(b[2])};{int(b[1])};{int(b[0])}m{RAMP[int(g) * ramp_max // 255]}"
                    for b, g in zip(row_bgr, row_gray)
                ]
                lines.append("".join(chars))

            elapsed_loop = max(time.perf_counter() - t0, 1e-6)
            fps = min(TARGET_FPS, 1.0 / elapsed_loop)
            state = "MOTION!" if motion > MOTION_THRESHOLD else "still"
            hud = (
                f"\x1b[0m\x1b[1;37m Webcam ASCII | {cols}x{rows} | {fps:4.1f} FPS | "
                f"diff: {motion:4.1f} [{state}]{snapped} | Ctrl+C to quit "
            )

            sys.stdout.write("\x1b[H" + "\n".join(lines) + "\n" + hud)
            sys.stdout.flush()

            work_time = time.perf_counter() - t0
            if work_time < frame_time:
                time.sleep(frame_time - work_time)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()