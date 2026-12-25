import math
import random
import tkinter as tk

WIDTH, HEIGHT = 820, 520
G = 260.0
DT = 0.035
MAX_TRAIL = 36

class Body:
    def __init__(self, x, y, vx, vy, mass, color):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.mass = mass
        self.radius = max(3, min(14, mass ** 0.35))
        self.color = color
        self.trail = []

class GravitySim:
    def __init__(self, root):
        self.root = root
        root.title("Gravity Sandbox")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#07090f", highlightthickness=0)
        self.canvas.pack()

        self.bodies = []
        self.drag_start = None
        self.drag_line = None

        self.seed_system()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        root.bind("<space>", lambda e: self.add_burst())
        root.bind("c", lambda e: self.clear())
        root.bind("r", lambda e: self.reset())

        self.hud = self.canvas.create_text(
            12, 12, anchor="nw", fill="#94a3b8",
            font=("Consolas", 10),
            text="Drag to launch | Space: burst | R: reset | C: clear"
        )
        self.loop()

    def seed_system(self):
        # Central heavy star + a few orbiting bodies
        self.bodies.append(Body(WIDTH / 2, HEIGHT / 2, 0, 0, 1800, "#fbbf24"))
        palette = ["#38bdf8", "#a78bfa", "#34d399", "#fb7185"]
        for i in range(4):
            angle = i * (math.tau / 4) + 0.4
            dist = 110 + i * 32
            speed = math.sqrt(G * 1800 / dist) * 0.92
            x = WIDTH / 2 + math.cos(angle) * dist
            y = HEIGHT / 2 + math.sin(angle) * dist
            vx = -math.sin(angle) * speed
            vy = math.cos(angle) * speed
            self.bodies.append(Body(x, y, vx, vy, random.uniform(18, 45), palette[i % len(palette)]))

    def reset(self):
        self.bodies.clear()
        self.seed_system()

    def clear(self):
        self.bodies.clear()

    def add_burst(self):
        cx, cy = WIDTH / 2, HEIGHT / 2
        for _ in range(18):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(45, 140)
            color = random.choice(["#38bdf8", "#c084fc", "#f472b6", "#2dd4bf"])
            self.bodies.append(Body(cx, cy, math.cos(angle) * speed, math.sin(angle) * speed, 8, color))

    def on_press(self, e):
        self.drag_start = (e.x, e.y)
        self.drag_line = self.canvas.create_line(e.x, e.y, e.x, e.y, fill="#e2e8f0", dash=(3, 3))

    def on_drag(self, e):
        if self.drag_start and self.drag_line:
            sx, sy = self.drag_start
            self.canvas.coords(self.drag_line, sx, sy, e.x, e.y)

    def on_release(self, e):
        if self.drag_start:
            sx, sy = self.drag_start
            vx = (sx - e.x) * 0.9
            vy = (sy - e.y) * 0.9
            color = random.choice(["#38bdf8", "#f97316", "#a78bfa", "#4ade80", "#f43f5e"])
            mass = 900 if (abs(vx) + abs(vy) < 12 and random.random() < 0.25) else random.uniform(20, 65)
            self.bodies.append(Body(sx, sy, vx, vy, mass, color))
        if self.drag_line:
            self.canvas.delete(self.drag_line)
        self.drag_start = None
        self.drag_line = None

    def step(self):
        n = len(self.bodies)
        ax = [0.0] * n
        ay = [0.0] * n

        for i in range(n):
            bi = self.bodies[i]
            for j in range(i + 1, n):
                bj = self.bodies[j]
                dx = bj.x - bi.x
                dy = bj.y - bi.y
                dist_sq = dx * dx + dy * dy + 400.0  # softening prevents infinite slingshots
                inv_dist = 1.0 / math.sqrt(dist_sq)
                force = G * inv_dist * inv_dist * inv_dist
                ax[i] += dx * force * bj.mass
                ay[i] += dy * force * bj.mass
                ax[j] -= dx * force * bi.mass
                ay[j] -= dy * force * bi.mass

        for i, b in enumerate(self.bodies):
            b.vx += ax[i] * DT
            b.vy += ay[i] * DT
            b.x += b.vx * DT
            b.y += b.vy * DT
            b.trail.append((b.x, b.y))
            if len(b.trail) > MAX_TRAIL:
                b.trail.pop(0)

    def draw(self):
        items = self.canvas.find_all()
        for item in items:
            if item not in (self.hud, self.drag_line):
                self.canvas.delete(item)

        for b in self.bodies:
            if len(b.trail) > 1:
                flat = [coord for pt in b.trail for coord in pt]
                self.canvas.create_line(*flat, fill=b.color, width=1, smooth=True)
            r = b.radius
            self.canvas.create_oval(b.x - r, b.y - r, b.x + r, b.y + r, fill=b.color, outline="")

        self.canvas.tag_raise(self.hud)
        if self.drag_line:
            self.canvas.tag_raise(self.drag_line)

    def loop(self):
        self.step()
        self.draw()
        self.root.after(16, self.loop)

if __name__ == "__main__":
    root = tk.Tk()
    GravitySim(root)
    root.mainloop()