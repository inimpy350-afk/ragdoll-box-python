"""RAGDOLL BOX - 1-5 choose a tool, left click uses it, right click spawns a
dummy, G toggles gravity, C clears."""
import math
import random
import tkinter as tk

W, H = 1000, 620
TOOLS = ["Grab", "Blaster", "Bomb", "Blade", "Black hole"]
root = tk.Tk()
root.title("Ragdoll Box")
c = tk.Canvas(root, width=W, height=H, bg="#1b2030", highlightthickness=0)
c.pack()
dummies, bits, splats, flashes = [], [], [], []
st = {"tool": 0, "held": None, "down": False, "gravity": True, "mx": 0, "my": 0, "last": (0, 0)}

POINTS = [(0, -50), (0, -30), (0, 10), (-22, -18), (-36, -2), (22, -18), (36, -2),
          (-12, 35), (-16, 62), (12, 35), (16, 62)]
BONES = [(0, 1), (1, 2), (1, 3), (3, 4), (1, 5), (5, 6), (2, 7), (7, 8), (2, 9), (9, 10)]


def spawn(x, y):
    if len(dummies) >= 15:
        dummies.pop(0)
    pts = [[x + px, y + py, x + px, y + py] for px, py in POINTS]  # x, y, old x, old y
    bones = [[pts[a], pts[b], math.dist(POINTS[a], POINTS[b])] for a, b in BONES]
    dummies.append(dict(p=pts, b=bones, color=random.choice(["#ffb020", "#4de1ff", "#ff6fb5", "#8cff66"])))


def paint(x, y, color, n=8):
    for _ in range(n):
        bits.append([x, y, random.uniform(-6, 6), random.uniform(-9, 3), color])


def push(point, dx, dy):
    point[2] -= dx
    point[3] -= dy


def blast(x, y, radius, force):
    for d in dummies:
        for p in d["p"]:
            dist = math.hypot(p[0] - x, p[1] - y) or 1
            if dist < radius:
                k = force * (1 - dist / radius)
                push(p, (p[0] - x) / dist * k, (p[1] - y) / dist * k)
        for bone in d["b"][:]:
            if math.dist(bone[0][:2], (x, y)) < radius / 3 and random.random() < .5:
                d["b"].remove(bone)
                paint(bone[0][0], bone[0][1], d["color"], 10)


def cut(a, b):
    for d in dummies:
        for bone in d["b"][:]:
            mid = ((bone[0][0] + bone[1][0]) / 2, (bone[0][1] + bone[1][1]) / 2)
            steps = int(math.dist(a, b) / 5) + 1
            if any(math.dist(mid, (a[0] + (b[0] - a[0]) * i / steps,
                                   a[1] + (b[1] - a[1]) * i / steps)) < 12 for i in range(steps + 1)):
                d["b"].remove(bone)
                paint(mid[0], mid[1], d["color"], 14)


def update():
    tool, mouse = TOOLS[st["tool"]], (st["mx"], st["my"])
    if st["down"] and tool == "Blade":
        cut(st["last"], mouse)
    st["last"] = mouse
    for d in dummies:
        for p in d["p"]:
            if st["down"] and tool == "Black hole":
                dist = math.hypot(mouse[0] - p[0], mouse[1] - p[1]) or 1
                push(p, (mouse[0] - p[0]) / dist * 1.4, (mouse[1] - p[1]) / dist * 1.4)
            vx, vy = (p[0] - p[2]) * .99, (p[1] - p[3]) * .99
            p[2], p[3] = p[0], p[1]
            p[0] += vx
            p[1] += vy + (.5 if st["gravity"] else 0)
        for _ in range(5):  # keep bones at their length and points inside the box
            if st["held"]:
                st["held"][0], st["held"][1] = mouse
            for a, b, length in d["b"]:
                dx, dy = b[0] - a[0], b[1] - a[1]
                dist = math.hypot(dx, dy) or 1
                k = (dist - length) / dist / 2
                a[0] += dx * k
                a[1] += dy * k
                b[0] -= dx * k
                b[1] -= dy * k
            for p in d["p"]:
                if not 5 < p[0] < W - 5:
                    p[0] = min(W - 5, max(5, p[0]))
                    p[2] = p[0] + (p[0] - p[2]) * .5
                if p[1] > H - 8:
                    p[1] = H - 8
                    p[2] += (p[0] - p[2]) * .3  # floor friction
                p[1] = max(5, p[1])
    for bit in bits[:]:
        bit[0] += bit[2]
        bit[1] += bit[3]
        bit[3] += .5
        if bit[1] > H - 8 or not 0 < bit[0] < W:
            splats.append((bit[0], min(bit[1], H - 8), random.randint(3, 8), bit[4]))
            bits.remove(bit)
    del splats[:-250]


def dot(x, y, r, color):
    c.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="")


def draw():
    c.delete("all")
    for x, y, r, color in splats:
        c.create_oval(x - r * 1.8, y - r / 2, x + r * 1.8, y + r / 2, fill=color, outline="")
    c.create_rectangle(0, H - 6, W, H, fill="#566078", outline="")
    for d in dummies:
        for a, b, _ in d["b"]:
            c.create_line(a[0], a[1], b[0], b[1], fill=d["color"], width=11, capstyle="round")
        head = d["p"][0]
        dot(head[0], head[1], 14, d["color"])
        dot(head[0] - 5, head[1] - 2, 2, "black")
        dot(head[0] + 5, head[1] - 2, 2, "black")
    for x, y, _, _, color in bits:
        dot(x, y, 4, color)
    for f in flashes[:]:
        dot(f[0], f[1], f[2], "#ffd23f")
        f[2] *= .7
        if f[2] < 3:
            flashes.remove(f)
    bar = "   ".join(f"[{i + 1}] {t}" if i == st["tool"] else f" {i + 1}  {t}" for i, t in enumerate(TOOLS))
    c.create_text(10, 15, text=bar, anchor="w", fill="white", font=("Consolas", 14, "bold"))
    c.create_text(10, 40, text="Right click: new dummy   G: gravity   C: clear",
                  anchor="w", fill="#9aa4c0", font=("Consolas", 11))


def click(e):
    st.update(down=True, mx=e.x, my=e.y, last=(e.x, e.y))
    tool = TOOLS[st["tool"]]
    if tool == "Grab":
        points = [p for d in dummies for p in d["p"]]
        if points:
            p = min(points, key=lambda p: math.dist(p[:2], (e.x, e.y)))
            if math.dist(p[:2], (e.x, e.y)) < 40:
                st["held"] = p
    elif tool in ("Blaster", "Bomb"):
        big = tool == "Bomb"
        flashes.append([e.x, e.y, 90 if big else 18])
        blast(e.x, e.y, 190 if big else 40, 28 if big else 14)


def move(e):
    st["mx"], st["my"] = e.x, e.y


def key(e):
    if e.char in "12345" and e.char:
        st["tool"] = int(e.char) - 1
    elif e.char == "g":
        st["gravity"] = not st["gravity"]
    elif e.char == "c":
        dummies.clear()
        bits.clear()
        splats.clear()


def loop():
    update()
    draw()
    root.after(20, loop)


c.bind("<Button-1>", click)
c.bind("<B1-Motion>", move)
c.bind("<Motion>", move)
c.bind("<ButtonRelease-1>", lambda e: st.update(down=False, held=None))
c.bind("<Button-3>", lambda e: spawn(e.x, e.y))
root.bind("<Key>", key)
for i in range(3):
    spawn(250 + i * 250, 300)
loop()
root.mainloop()
