"""
╔══════════════════════════════════════════════════════╗
║           NEON DASH — Geometry Platformer            ║
║         Built with Python + Tkinter (stdlib)         ║
║                                                      ║
║  Controls:                                           ║
║    SPACE / UP ARROW  →  Jump / Double Jump           ║
║    ESCAPE            →  Pause                        ║
║    Mouse Click       →  Jump (in-game)               ║
╚══════════════════════════════════════════════════════╝
"""

import tkinter as tk
import math, random, json, os, time

# ─── CONSTANTS ────────────────────────────────────────
W, H       = 900, 550
FPS        = 60
FLOOR_FRAC = 0.74
GRAVITY    = 0.55
JUMP_VEL   = -13.0
SAVE_FILE  = os.path.join(os.path.expanduser("~"), ".neondash_save.json")

# ─── COLOUR PALETTES ──────────────────────────────────
PALETTES = [
    {"sky": ["#030010", "#050028"], "grid": "#0a1a4a", "line": "#00FFFF",
     "stars": ["#00FFFF", "#FF00FF", "#FFD700", "#FF69B4"]},
    {"sky": ["#001000", "#002010"], "grid": "#0a2a1a", "line": "#00FF88",
     "stars": ["#00FF88", "#FFFF00", "#00FFCC", "#88FF00"]},
    {"sky": ["#100005", "#200010"], "grid": "#2a0a15", "line": "#FF4488",
     "stars": ["#FF4488", "#FF0044", "#FF88AA", "#FFB0C8"]},
]

SKINS = [
    {"name": "Default", "color": "#00FFFF", "cost": 0},
    {"name": "Flame",   "color": "#FF4400", "cost": 20},
    {"name": "Neon",    "color": "#FF00FF", "cost": 30},
    {"name": "Gold",    "color": "#FFD700", "cost": 50},
    {"name": "Ghost",   "color": "#AAAAFF", "cost": 40},
    {"name": "Matrix",  "color": "#00FF44", "cost": 60},
    {"name": "Blood",   "color": "#FF0033", "cost": 80},
]

ACHIEVEMENTS = [
    {"id": "first_jump",    "name": "First Jump",    "desc": "Jump for the first time"},
    {"id": "first_coin",    "name": "Coin Collector","desc": "Collect your first coin"},
    {"id": "first_gem",     "name": "Gem Hunter",    "desc": "Collect your first gem"},
    {"id": "finish_easy",   "name": "Beginner",      "desc": "Complete Easy mode"},
    {"id": "finish_normal", "name": "Normal Gamer",  "desc": "Complete Normal mode"},
    {"id": "finish_hard",   "name": "Hardcore",      "desc": "Complete Hard mode"},
    {"id": "finish_extreme","name": "God Mode",       "desc": "Complete Extreme mode"},
    {"id": "score_100",     "name": "Century",       "desc": "Score 100 points"},
    {"id": "score_500",     "name": "High Roller",   "desc": "Score 500 points"},
    {"id": "buy_skin",      "name": "Fashionista",   "desc": "Unlock a skin"},
]

DIFF = {
    "easy":    {"speed": 4.0,  "checkpoints": True},
    "normal":  {"speed": 5.5,  "checkpoints": False},
    "hard":    {"speed": 7.0,  "checkpoints": False},
    "extreme": {"speed": 9.0,  "checkpoints": False},
}

LEVEL_LEN = 11000

# ─── SAVE / LOAD ──────────────────────────────────────
def load_save():
    default = {"coins": 0, "best": 0, "unlocked": [0],
               "skin": 0, "ach": {}}
    try:
        with open(SAVE_FILE) as f:
            d = json.load(f)
            default.update(d)
    except Exception:
        pass
    return default

def write_save(s):
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(s, f)
    except Exception:
        pass

# ─── HELPERS ──────────────────────────────────────────
def lerp_color(c1, c2, t):
    r1,g1,b1 = int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
    r2,g2,b2 = int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
    r = int(r1 + (r2-r1)*t)
    g = int(g1 + (g2-g1)*t)
    b = int(b1 + (b2-b1)*t)
    return f"#{r:02x}{g:02x}{b:02x}"

def hex_alpha(hex_col, alpha):
    """Simulate alpha by blending with black."""
    r = int(hex_col[1:3], 16)
    g = int(hex_col[3:5], 16)
    b = int(hex_col[5:7], 16)
    r = int(r * alpha); g = int(g * alpha); b = int(b * alpha)
    return f"#{r:02x}{g:02x}{b:02x}"

def rainbow_color(t):
    h = (t * 3) % 360
    h /= 60
    i = int(h)
    f = h - i
    q = 1 - f
    rgb = [
        (1,f,0),(q,1,0),(0,1,f),(0,q,1),(f,0,1),(1,0,q)
    ][i % 6]
    return "#{:02x}{:02x}{:02x}".format(
        int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))

# ─── LEVEL BUILDER ────────────────────────────────────
def build_level(difficulty, floor_y):
    objects = []
    cx = 550
    gap = lambda: random.randint(80, 130)
    d = difficulty

    def spike(x, y_off=0):
        objects.append({"type": "spike", "x": x, "y": floor_y - 40 - y_off,
                         "w": 30, "h": 40})

    def ceil_spike(x):
        objects.append({"type": "ceil_spike", "x": x, "y": 0, "w": 30, "h": 40})

    def platform(x, y, w, moving=False):
        objects.append({"type": "platform", "x": x, "y": y, "w": w, "h": 14,
                         "moving": moving, "base_y": y,
                         "phase": random.random() * math.pi * 2,
                         "amp": 55, "spd": 0.035})

    def coin(x, y):
        objects.append({"type": "coin", "x": x, "y": y, "r": 9,
                         "collected": False, "pulse": random.random() * math.pi * 2})

    def gem(x, y):
        objects.append({"type": "gem", "x": x, "y": y, "r": 11,
                         "collected": False, "angle": 0,
                         "pulse": random.random() * math.pi * 2})

    def portal(x, kind):
        objects.append({"type": "portal", "x": x, "y": floor_y - 115,
                         "w": 38, "h": 95, "kind": kind})

    def wall(x, h):
        objects.append({"type": "wall", "x": x, "y": floor_y - h, "w": 20, "h": h})

    def checkpoint(x):
        if DIFF[difficulty]["checkpoints"]:
            objects.append({"type": "checkpoint", "x": x, "y": floor_y - 60,
                             "w": 18, "h": 60, "triggered": False})

    def rot_obs(x):
        objects.append({"type": "rot_obs", "x": x, "y": floor_y - 48,
                         "r": 26, "angle": 0,
                         "spd": 0.04 + random.random() * 0.03})

    # Intro coins
    for i in range(5):
        coin(cx + i * 80, floor_y - 60)
    cx += 560

    while cx < LEVEL_LEN - 800:
        roll = random.random()
        if roll < 0.12:
            n = 1 + (1 if d=="easy" else 2 if d=="normal" else 3 if d=="hard" else 4)
            for i in range(n): spike(cx + i * 50)
            cx += n * 50 + gap()
        elif roll < 0.22:
            py = floor_y - random.randint(80, 160)
            platform(cx, py, random.randint(90, 150), d != "easy")
            coin(cx + 50, py - 28)
            cx += 200 + gap()
        elif roll < 0.30:
            wh = random.randint(55, 100)
            wall(cx, wh)
            cx += gap() + 20
        elif roll < 0.37:
            kind = random.choice(["speed_up", "speed_down", "gravity_flip"])
            portal(cx, kind)
            gem(cx + 18, floor_y - 138)
            cx += 250
        elif roll < 0.43 and d != "easy":
            ceil_spike(cx); ceil_spike(cx + 50)
            cx += 200
        elif roll < 0.50:
            rot_obs(cx)
            cx += 150
        elif roll < 0.56:
            py = floor_y - random.randint(110, 170)
            platform(cx, py, 85, True)
            coin(cx + 42, py - 28); gem(cx + 42, py - 56)
            cx += 220
        elif roll < 0.62 and d == "extreme":
            spike(cx); spike(cx + 60); ceil_spike(cx + 30)
            cx += 200
        elif roll < 0.70:
            for i in range(4): coin(cx + i * 55, floor_y - 78)
            cx += 300
        elif roll < 0.76:
            py = floor_y - random.randint(90, 140)
            platform(cx, py, 78)
            gem(cx + 38, py - 32)
            cx += 180
        else:
            spike(cx)
            for i in range(2): coin(cx + 38 + i * 50, floor_y - 88)
            cx += gap() + 80

        if cx % 800 < 100: checkpoint(cx)

    # End gems
    cx = LEVEL_LEN - 600
    for i in range(3): gem(cx + i * 80, floor_y - 100)
    objects.append({"type": "finish", "x": LEVEL_LEN - 140,
                     "y": floor_y - 200, "w": 55, "h": 200})
    return objects

# ─── PARTICLE ─────────────────────────────────────────
def make_particles(x, y, color, count=8, spread=3.0, life=28):
    ps = []
    for _ in range(count):
        a = random.uniform(0, math.pi * 2)
        s = random.uniform(0.5, 1.0) * spread
        ps.append({"x": x, "y": y,
                   "vx": math.cos(a)*s, "vy": math.sin(a)*s,
                   "life": life, "max_life": life,
                   "color": color, "r": random.uniform(2, 4)})
    return ps

# ─── MAIN APPLICATION ─────────────────────────────────
class NeonDash:
    def __init__(self, root):
        self.root = root
        self.root.title("Neon Dash — Geometry Platformer")
        self.root.resizable(False, False)
        self.root.configure(bg="#000000")

        self.canvas = tk.Canvas(root, width=W, height=H,
                                bg="#000000", highlightthickness=0)
        self.canvas.pack()

        self.save = load_save()
        self.game = None
        self.screen = "main"
        self.tick = 0
        self.ach_toast = None
        self.ach_toast_timer = 0

        self._bind_keys()
        self.show_main_menu()
        self._loop()

    # ── INPUT ──────────────────────────────────────────
    def _bind_keys(self):
        self.root.bind("<space>",    self._on_jump)
        self.root.bind("<Up>",       self._on_jump)
        self.root.bind("<Escape>",   self._on_escape)
        self.canvas.bind("<Button-1>", self._on_click)

    def _on_jump(self, e=None):
        if self.game and self.game["state"] == "playing" and not self.game["paused"]:
            self.game["jump_queued"] = True

    def _on_escape(self, e=None):
        if self.game and self.game["state"] == "playing":
            self._toggle_pause()

    def _on_click(self, e=None):
        if self.game and self.game["state"] == "playing" and not self.game["paused"]:
            self.game["jump_queued"] = True

    # ── GAME LOOP ──────────────────────────────────────
    def _loop(self):
        t0 = time.time()
        self.tick += 1
        if self.game and self.game["state"] == "playing" and not self.game["paused"]:
            self._update()
        self._render()
        elapsed = (time.time() - t0) * 1000
        delay = max(1, int(1000 / FPS - elapsed))
        self.root.after(delay, self._loop)

    # ── START GAME ─────────────────────────────────────
    def start_game(self, difficulty):
        self.canvas.delete("menu")
        floor_y = int(H * FLOOR_FRAC)
        pal = random.choice(PALETTES)
        spd = DIFF[difficulty]["speed"]
        objs = build_level(difficulty, floor_y)

        stars = [{"x": random.uniform(0, 4000),
                   "y": random.uniform(0, floor_y * 0.8),
                   "r": random.uniform(0.8, 2.2),
                   "twinkle": random.uniform(0, math.pi * 2),
                   "layer": random.randint(1, 3)}
                  for _ in range(70)]

        self.game = {
            "difficulty": difficulty,
            "state": "playing",
            "paused": False,
            "cam_x": 0.0,
            "speed": spd,
            "base_speed": spd,
            "floor_y": floor_y,
            "objects": objs,
            "particles": [],
            "palette": pal,
            "stars": stars,
            "beat": 0.0,
            "beat_timer": 0,
            "beat_interval": 45 if difficulty=="easy" else 35 if difficulty=="normal" else 28 if difficulty=="hard" else 22,
            "last_checkpoint": None,
            "player": {
                "x": 115.0, "y": float(floor_y - 30),
                "w": 28, "h": 28,
                "vy": 0.0,
                "grounded": False,
                "jumps": 0,
                "max_jumps": 2,
                "grav_dir": 1,
                "angle": 0.0,
                "dead": False,
                "skin": self.save["skin"],
            },
            "coins": 0, "gems": 0, "score": 0, "pct": 0,
            "jump_queued": False,
        }
        self.screen = "game"

    # ── UPDATE ─────────────────────────────────────────
    def _update(self):
        g = self.game
        p = g["player"]
        t = self.tick

        # Beat
        g["beat_timer"] += 1
        if g["beat_timer"] >= g["beat_interval"]:
            g["beat_timer"] = 0; g["beat"] = 1.0
        else:
            g["beat"] = max(0.0, g["beat"] - 0.05)

        # Jump
        if g["jump_queued"]:
            g["jump_queued"] = False
            if p["jumps"] < p["max_jumps"]:
                p["vy"] = JUMP_VEL * p["grav_dir"]
                p["jumps"] += 1
                g["particles"] += make_particles(
                    p["x"] + p["w"]/2,
                    p["y"] + (p["h"] if p["grav_dir"] > 0 else 0),
                    "#00FFFF", 10, 3.0, 22)
                self._unlock("first_jump")

        # Physics
        p["vy"] += GRAVITY * p["grav_dir"]
        p["vy"] = max(-16, min(16, p["vy"]))
        p["y"] += p["vy"]

        # Floor/ceil
        if p["grav_dir"] > 0:
            if p["y"] + p["h"] >= g["floor_y"]:
                p["y"] = g["floor_y"] - p["h"]
                p["vy"] = 0; p["grounded"] = True; p["jumps"] = 0
            else:
                p["grounded"] = False
        else:
            if p["y"] <= 0:
                p["y"] = 0
                p["vy"] = 0; p["grounded"] = True; p["jumps"] = 0
            else:
                p["grounded"] = False

        p["angle"] += 0.07 * (0.3 if p["grounded"] else 1.0)

        pL = p["x"]; pR = p["x"] + p["w"]
        pT = p["y"]; pB = p["y"] + p["h"]

        for obj in g["objects"]:
            if obj.get("collected") or obj.get("triggered"):
                continue
            sx = obj["x"] - g["cam_x"]
            if sx < -220 or sx > W + 220:
                continue
            ot = obj["type"]

            if ot in ("platform", "wall"):
                if obj.get("moving"):
                    obj["y"] = obj["base_y"] + math.sin(t * obj["spd"] + obj["phase"]) * obj["amp"]
                oy = obj["y"]
                if (pR > sx + 4 and pL < sx + obj["w"] - 4
                        and pB >= oy and pT <= oy + obj["h"]):
                    if p["vy"] >= 0 and pT < oy:
                        p["y"] = oy - p["h"]; p["vy"] = 0
                        p["grounded"] = True; p["jumps"] = 0
                    elif p["vy"] < 0 and pB > oy + obj["h"]:
                        p["y"] = oy + obj["h"]; p["vy"] = 0
                    else:
                        self._die(); return

            elif ot == "spike":
                pad = 5
                if (pR > sx+pad and pL < sx+obj["w"]-pad
                        and pB > obj["y"]+pad and pT < obj["y"]+obj["h"]-pad):
                    self._die(); return

            elif ot == "ceil_spike":
                pad = 5
                if (pR > sx+pad and pL < sx+obj["w"]-pad
                        and pB > pad and pT < 40-pad):
                    self._die(); return

            elif ot == "rot_obs":
                obj["angle"] += obj["spd"]
                dist = math.hypot(p["x"]+p["w"]/2 - sx, p["y"]+p["h"]/2 - obj["y"])
                if dist < obj["r"] + 5:
                    self._die(); return

            elif ot == "coin":
                obj["pulse"] = (obj["pulse"] + 0.07) % (math.pi * 2)
                if (abs(p["x"]+p["w"]/2 - sx) < obj["r"]*1.8
                        and abs(p["y"]+p["h"]/2 - obj["y"]) < obj["r"]*1.8):
                    obj["collected"] = True
                    g["coins"] += 1; g["score"] += 10
                    g["particles"] += make_particles(sx, obj["y"], "#FFD700", 10, 4, 28)
                    self._unlock("first_coin")
                    if g["score"] >= 100: self._unlock("score_100")
                    if g["score"] >= 500: self._unlock("score_500")

            elif ot == "gem":
                obj["pulse"] = (obj["pulse"] + 0.05) % (math.pi * 2)
                obj["angle"] = (obj["angle"] + 0.04) % (math.pi * 2)
                if (abs(p["x"]+p["w"]/2 - sx) < obj["r"]*2
                        and abs(p["y"]+p["h"]/2 - obj["y"]) < obj["r"]*2):
                    obj["collected"] = True
                    g["gems"] += 1; g["score"] += 25
                    g["particles"] += make_particles(sx, obj["y"], "#00FFFF", 14, 5, 32)
                    self._unlock("first_gem")

            elif ot == "portal":
                if (p["x"]+p["w"] > sx and p["x"] < sx+obj["w"]
                        and p["y"]+p["h"] > obj["y"] and p["y"] < obj["y"]+obj["h"]):
                    k = obj["kind"]
                    if k == "speed_up":
                        g["speed"] = min(g["base_speed"]*1.8, g["speed"]+1)
                    elif k == "speed_down":
                        g["speed"] = max(g["base_speed"]*0.6, g["speed"]-1)
                    elif k == "gravity_flip":
                        p["grav_dir"] = -1; p["vy"] = 0
                    elif k == "gravity_norm":
                        p["grav_dir"] = 1; p["vy"] = 0
                    col = "#FF00FF" if "grav" in k else "#00FF88"
                    g["particles"] += make_particles(
                        sx+obj["w"]/2, obj["y"]+obj["h"]/2, col, 18, 5, 36)

            elif ot == "checkpoint":
                if p["x"]+p["w"] > sx and p["x"] < sx+obj["w"]:
                    obj["triggered"] = True
                    g["last_checkpoint"] = {
                        "cam_x": g["cam_x"], "y": p["y"],
                        "coins": g["coins"], "gems": g["gems"], "score": g["score"]
                    }
                    g["particles"] += make_particles(
                        sx+obj["w"]/2, obj["y"], "#00FF88", 14, 4, 36)

            elif ot == "finish":
                if p["x"]+p["w"] > sx and p["x"] < sx+obj["w"]:
                    self._win(); return

        # Scroll
        g["cam_x"] += g["speed"]
        g["pct"] = min(100, int(g["cam_x"] / LEVEL_LEN * 100))

        # Particles
        g["particles"] = [
            {**pt, "x": pt["x"]+pt["vx"], "y": pt["y"]+pt["vy"],
             "vy": pt["vy"]+0.1, "life": pt["life"]-1}
            for pt in g["particles"] if pt["life"] > 1
        ]

    # ── DIE ────────────────────────────────────────────
    def _die(self):
        g = self.game; p = g["player"]
        p["dead"] = True
        g["particles"] += make_particles(p["x"]+14, p["y"]+14, "#FF4444", 28, 5, 45)

        if DIFF[g["difficulty"]]["checkpoints"] and g["last_checkpoint"]:
            cp = g["last_checkpoint"]
            def respawn():
                if not self.game: return
                self.game["cam_x"] = cp["cam_x"]
                self.game["player"]["y"] = cp["y"]
                self.game["player"]["vy"] = 0
                self.game["player"]["dead"] = False
                self.game["player"]["grav_dir"] = 1
                self.game["coins"] = cp["coins"]
                self.game["gems"] = cp["gems"]
                self.game["score"] = cp["score"]
            self.root.after(500, respawn)
            return

        g["state"] = "dead"
        self.root.after(500, self._show_death_screen)

    # ── WIN ────────────────────────────────────────────
    def _win(self):
        g = self.game
        g["state"] = "won"
        if g["score"] > self.save["best"]:
            self.save["best"] = g["score"]
        self.save["coins"] += g["coins"]
        self._unlock("finish_" + g["difficulty"])
        write_save(self.save)
        self.root.after(300, self._show_win_screen)

    # ── PAUSE ──────────────────────────────────────────
    def _toggle_pause(self):
        if not self.game: return
        self.game["paused"] = not self.game["paused"]
        if self.game["paused"]:
            self.screen = "pause"
            self._draw_pause_overlay()
        else:
            self.canvas.delete("overlay")
            self.screen = "game"

    # ── UNLOCK ACHIEVEMENT ─────────────────────────────
    def _unlock(self, aid):
        if not self.save["ach"].get(aid):
            self.save["ach"][aid] = True
            write_save(self.save)
            name = next((a["name"] for a in ACHIEVEMENTS if a["id"]==aid), aid)
            self._toast(f"Achievement: {name}")

    def _toast(self, msg):
        self.ach_toast = msg
        self.ach_toast_timer = 180

    # ══════════════════════════════════════════════════
    #  RENDER
    # ══════════════════════════════════════════════════
    def _render(self):
        c = self.canvas
        c.delete("frame")
        t = self.tick

        if self.game and self.screen == "game":
            self._draw_game(t)
        # Achievement toast
        if self.ach_toast and self.ach_toast_timer > 0:
            self.ach_toast_timer -= 1
            alpha = min(1.0, self.ach_toast_timer / 30)
            col = hex_alpha("#00FF88", alpha)
            c.create_rectangle(W-260, H-80, W-10, H-40,
                                fill=hex_alpha("#001a0f", alpha),
                                outline=col, width=1, tags="frame")
            c.create_text(W-135, H-60, text=f"🏆 {self.ach_toast}",
                          fill=col, font=("Consolas", 11, "bold"), tags="frame")
            if self.ach_toast_timer <= 0:
                self.ach_toast = None

    def _draw_game(self, t):
        c = self.canvas
        g = self.game
        p = g["player"]
        pal = g["palette"]
        floor_y = g["floor_y"]
        cam_x = g["cam_x"]

        # Sky gradient (simulate with 2 rectangles)
        c.create_rectangle(0, 0, W, floor_y,
                            fill=pal["sky"][0], outline="", tags="frame")
        c.create_rectangle(0, floor_y*0.5, W, floor_y,
                            fill=pal["sky"][1], outline="", tags="frame")

        # Stars
        for s in g["stars"]:
            s["twinkle"] = (s["twinkle"] + 0.02) % (math.pi*2)
            a = 0.4 + 0.4 * math.sin(s["twinkle"])
            sx = (s["x"] - cam_x * (1/s["layer"])) % W
            col = pal["stars"][s["layer"] % len(pal["stars"])]
            col = hex_alpha(col, a)
            r = s["r"]
            c.create_oval(sx-r, s["y"]-r, sx+r, s["y"]+r,
                          fill=col, outline="", tags="frame")

        # Grid lines
        gc = pal["grid"]
        grid_sp = 80
        off_x = int(cam_x * 0.3) % grid_sp
        for gx in range(-grid_sp + off_x, W + grid_sp, grid_sp):
            c.create_line(gx, 0, gx, floor_y, fill=gc, tags="frame")
        for gy in range(0, floor_y, 80):
            c.create_line(0, gy, W, gy, fill=gc, tags="frame")

        # Beat flash
        if g["beat"] > 0.05:
            col = hex_alpha("#FFFFFF", g["beat"] * 0.06)
            c.create_rectangle(0, 0, W, H, fill=col, outline="", tags="frame")

        # Ground
        c.create_rectangle(0, floor_y, W, H, fill="#080820", outline="", tags="frame")
        glow = pal["line"]
        c.create_line(0, floor_y, W, floor_y, fill=glow, width=2, tags="frame")
        # glow line
        c.create_line(0, floor_y+1, W, floor_y+1,
                      fill=hex_alpha(glow, 0.3), width=3, tags="frame")

        # Objects
        for obj in g["objects"]:
            if obj.get("collected"):
                continue
            sx = obj["x"] - cam_x
            if sx < -200 or sx > W + 200:
                continue
            ot = obj["type"]

            if ot == "spike":
                oy = obj["y"]
                pts = [sx, oy+obj["h"], sx+obj["w"]//2, oy, sx+obj["w"], oy+obj["h"]]
                c.create_polygon(pts, fill="#FF3333", outline="#FF8888",
                                 width=1, tags="frame")

            elif ot == "ceil_spike":
                pts = [sx, 0, sx+obj["w"]//2, 40, sx+obj["w"], 0]
                c.create_polygon(pts, fill="#FF3333", outline="#FF8888",
                                 width=1, tags="frame")

            elif ot == "platform":
                if obj.get("moving"):
                    obj["y"] = obj["base_y"] + math.sin(
                        t*obj["spd"]+obj["phase"]) * obj["amp"]
                col = "#FF88FF" if obj.get("moving") else "#8888FF"
                c.create_rectangle(sx, obj["y"], sx+obj["w"], obj["y"]+obj["h"],
                                   fill=col, outline="#FFFFFF", width=1, tags="frame")

            elif ot == "wall":
                c.create_rectangle(sx, obj["y"], sx+obj["w"],
                                   obj["y"]+obj["h"],
                                   fill="#446688", outline="#88AACC",
                                   width=1, tags="frame")

            elif ot == "coin":
                pulse = 1 + 0.15 * math.sin(obj["pulse"])
                r = obj["r"] * pulse
                c.create_oval(sx-r, obj["y"]-r, sx+r, obj["y"]+r,
                              fill="#FFD700", outline="#FFFFFF",
                              width=1, tags="frame")
                c.create_text(sx, obj["y"], text="$",
                              fill="#FFF8DC", font=("Arial", 7, "bold"),
                              tags="frame")

            elif ot == "gem":
                obj["angle"] = (obj["angle"] + 0.04) % (math.pi*2)
                sc = 1 + 0.2 * math.sin(obj["pulse"])
                r = obj["r"] * sc
                a = obj["angle"]
                # Draw octagon rotated
                pts = []
                for i in range(8):
                    ang = a + i * math.pi / 4
                    px2 = sx + math.cos(ang) * r
                    py2 = obj["y"] + math.sin(ang) * r
                    pts.extend([px2, py2])
                c.create_polygon(pts, fill="#00FFFF", outline="#FFFFFF",
                                 width=1, tags="frame")

            elif ot == "portal":
                k = obj["kind"]
                pulse2 = 0.5 + 0.5 * math.sin(t * 0.08)
                colors = {"speed_up": "#00FF44", "speed_down": "#FF8800",
                          "gravity_flip": "#FF00FF", "gravity_norm": "#FF00FF",
                          "teleport": "#FFFF00"}
                col = colors.get(k, "#00FFFF")
                labels = {"speed_up": "FAST", "speed_down": "SLOW",
                          "gravity_flip": "FLIP", "gravity_norm": "NORM",
                          "teleport": "TELE"}
                lbl = labels.get(k, "?")
                bw = int(2 + pulse2 * 2)
                c.create_rectangle(sx, obj["y"], sx+obj["w"], obj["y"]+obj["h"],
                                   fill=hex_alpha(col, 0.12),
                                   outline=col, width=bw, tags="frame")
                c.create_text(sx+obj["w"]//2, obj["y"]+obj["h"]//2,
                              text=lbl, fill=col,
                              font=("Consolas", 8, "bold"), tags="frame")

            elif ot == "rot_obs":
                obj["angle"] = (obj["angle"] + obj["spd"]) % (math.pi*2)
                cx2 = sx; cy2 = obj["y"]; r = obj["r"]
                for i in range(4):
                    ang = obj["angle"] + i * math.pi/2
                    ex = cx2 + math.cos(ang) * r
                    ey = cy2 + math.sin(ang) * r
                    c.create_polygon(
                        cx2+math.cos(ang-0.3)*4, cy2+math.sin(ang-0.3)*4,
                        ex, ey,
                        cx2+math.cos(ang+0.3)*4, cy2+math.sin(ang+0.3)*4,
                        fill="#FF4400", outline="", tags="frame")
                c.create_oval(cx2-7, cy2-7, cx2+7, cy2+7,
                              fill="#FF8800", outline="", tags="frame")

            elif ot == "checkpoint":
                if not obj.get("triggered"):
                    c.create_rectangle(sx, obj["y"], sx+obj["w"],
                                       obj["y"]+obj["h"],
                                       fill="#006633", outline="#00FF88",
                                       width=2, tags="frame")
                    c.create_text(sx+obj["w"]//2, obj["y"]+22,
                                  text="CP", fill="#00FF88",
                                  font=("Arial", 8, "bold"), tags="frame")

            elif ot == "finish":
                c.create_rectangle(sx, obj["y"], sx+obj["w"],
                                   obj["y"]+obj["h"],
                                   fill="#FFD700", outline="#FFFFFF",
                                   width=2, tags="frame")
                c.create_text(sx+obj["w"]//2, obj["y"]+obj["h"]//2,
                              text="FINISH", fill="#000000",
                              font=("Arial", 9, "bold"), tags="frame")

        # Particles
        for pt in g["particles"]:
            a = pt["life"] / pt["max_life"]
            r = pt["r"] * a
            col = hex_alpha(pt["color"], a)
            c.create_oval(pt["x"]-r, pt["y"]-r, pt["x"]+r, pt["y"]+r,
                          fill=col, outline="", tags="frame")

        # Player
        if not p["dead"]:
            px, py = p["x"], p["y"]
            pw, ph = p["w"], p["h"]
            skin_idx = p.get("skin", 0)
            skin = SKINS[skin_idx] if skin_idx < len(SKINS) else SKINS[0]
            col = skin["color"]
            if skin["name"] == "Rainbow":
                col = rainbow_color(t)
            # Rotate by drawing polygon
            ang = p["angle"]
            hw = pw/2; hh = ph/2
            corners = [(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]
            cos_a = math.cos(ang); sin_a = math.sin(ang)
            cx2 = px + hw; cy2 = py + hh
            pts = []
            for (rx, ry) in corners:
                pts.extend([cx2 + rx*cos_a - ry*sin_a,
                             cy2 + rx*sin_a + ry*cos_a])
            c.create_polygon(pts, fill=col, outline="#FFFFFF",
                             width=2, tags="frame")
            # Inner
            inner_pts = []
            for (rx, ry) in [(-hw+5,-hh+5),(hw-5,-hh+5),(hw-5,hh-5),(-hw+5,hh-5)]:
                inner_pts.extend([cx2 + rx*cos_a - ry*sin_a,
                                  cy2 + rx*sin_a + ry*cos_a])
            c.create_polygon(inner_pts, fill=hex_alpha(col, 0.25),
                             outline="", tags="frame")

        # HUD
        self._draw_hud()

    def _draw_hud(self):
        g = self.game
        c = self.canvas
        # Top bar
        c.create_rectangle(0, 0, W, 42, fill="#00000099",
                           outline="", tags="frame")
        c.create_text(14, 12, text=f"● {g['coins']}", anchor="nw",
                      fill="#FFD700", font=("Consolas", 13, "bold"), tags="frame")
        c.create_text(110, 12, text=f"◆ {g['gems']}", anchor="nw",
                      fill="#00FFFF", font=("Consolas", 13, "bold"), tags="frame")
        c.create_text(210, 12, text=f"★ {g['score']}", anchor="nw",
                      fill="#FF69B4", font=("Consolas", 13, "bold"), tags="frame")
        c.create_text(W//2, 14, text=g["difficulty"].upper(), anchor="n",
                      fill="#ffffff44", font=("Consolas", 11), tags="frame")
        c.create_text(W-10, 12, text="[ESC] Pause", anchor="ne",
                      fill="#ffffff44", font=("Consolas", 10), tags="frame")

        # Progress bar
        bar_w = int(W * 0.55)
        bx = (W - bar_w) // 2
        by = H - 18
        c.create_rectangle(bx, by, bx+bar_w, by+8,
                           fill="#ffffff22", outline="#ffffff33",
                           width=1, tags="frame")
        fill_w = int(bar_w * g["pct"] / 100)
        if fill_w > 2:
            c.create_rectangle(bx, by, bx+fill_w, by+8,
                               fill="#00FFFF", outline="", tags="frame")
        c.create_text(W//2, by-4, text=f"{g['pct']}%",
                      fill="#ffffff66", font=("Arial", 9), tags="frame")

    # ══════════════════════════════════════════════════
    #  MENUS
    # ══════════════════════════════════════════════════
    def _clear_menu(self):
        self.canvas.delete("menu")
        # Remove any Tkinter widgets
        for w in self.root.winfo_children():
            if isinstance(w, (tk.Frame, tk.Button, tk.Label)):
                w.destroy()

    def _panel(self, x, y, w, h, title, title_color="#00FFFF"):
        c = self.canvas
        # Shadow
        c.create_rectangle(x+4, y+4, x+w+4, y+h+4,
                           fill="#00000088", outline="", tags="menu")
        # Panel
        c.create_rectangle(x, y, x+w, y+h,
                           fill="#050515", outline="#333366",
                           width=2, tags="menu")
        # Title
        if title:
            c.create_text(x+w//2, y+28, text=title,
                         fill=title_color,
                         font=("Consolas", 20, "bold"), tags="menu")
        return x, y, w

    def _btn(self, x, y, w, h, text, cmd, fill="#1a1a4a", fg="#00FFFF",
             outline="#00FFFF"):
        c = self.canvas
        tag = f"btn_{x}_{y}"
        c.create_rectangle(x, y, x+w, y+h, fill=fill,
                           outline=outline, width=1, tags=("menu", tag))
        c.create_text(x+w//2, y+h//2, text=text, fill=fg,
                     font=("Consolas", 12, "bold"), tags=("menu", tag))
        c.tag_bind(tag, "<Button-1>", lambda e: cmd())
        c.tag_bind(tag, "<Enter>",
                   lambda e: c.itemconfig(tag, fill=hex_alpha(outline, 0.25)))
        c.tag_bind(tag, "<Leave>",
                   lambda e: c.itemconfig(tag, fill=fill))

    # ── MAIN MENU ──────────────────────────────────────
    def show_main_menu(self):
        self._clear_menu()
        c = self.canvas
        self.screen = "main"
        self.game = None

        # Animated bg
        for i in range(60):
            x = random.randint(0, W); y = random.randint(0, H)
            r = random.uniform(0.5, 2)
            col = random.choice(["#00FFFF","#FF00FF","#FFD700","#FF69B4"])
            col = hex_alpha(col, random.uniform(0.2, 0.5))
            c.create_oval(x-r,y-r,x+r,y+r, fill=col, outline="", tags="menu")

        px, py, pw = self._panel(W//2-180, 80, 360, 400, "")
        # Gradient title
        c.create_text(W//2, py+38, text="NEON DASH",
                     fill="#00FFFF", font=("Consolas", 28, "bold"), tags="menu")
        c.create_text(W//2, py+65, text="Geometry Platformer",
                     fill="#ffffff55", font=("Consolas", 12), tags="menu")

        bx = px + 30; bw = pw - 60; bh = 38; gap2 = 12
        by = py + 95

        self._btn(bx, by, bw, bh, "▶  PLAY",
                  lambda: self.show_level_select(),
                  fill="#002244", fg="#00FFFF", outline="#00FFFF")
        by += bh + gap2
        self._btn(bx, by, bw, bh, "🎨  CUBE SKINS",
                  lambda: self.show_skins(),
                  fill="#220044", fg="#FF00FF", outline="#FF00FF")
        by += bh + gap2
        self._btn(bx, by, bw, bh, "🏆  ACHIEVEMENTS",
                  lambda: self.show_achievements(),
                  fill="#222200", fg="#FFD700", outline="#FFD700")
        by += bh + gap2
        self._btn(bx, by, bw, bh, "❓  HOW TO PLAY",
                  lambda: self.show_howto(),
                  fill="#1a1a1a", fg="#ffffff", outline="#555555")

        c.create_text(W//2, py+380,
                     text=f"Best Score: {self.save['best']}   Coins: {self.save['coins']}",
                     fill="#FFD700", font=("Consolas", 11), tags="menu")

    # ── LEVEL SELECT ───────────────────────────────────
    def show_level_select(self):
        self._clear_menu()
        c = self.canvas; self.screen = "level_select"
        px, py, pw = self._panel(W//2-200, 100, 400, 350, "SELECT DIFFICULTY")

        diffs = [
            ("😊  EASY",    "easy",    "#002200", "#00FF88", "#00FF88"),
            ("😐  NORMAL",  "normal",  "#000033", "#00BFFF", "#00BFFF"),
            ("😤  HARD",    "hard",    "#220800", "#FF8C00", "#FF8C00"),
            ("💀  EXTREME", "extreme", "#220011", "#FF0060", "#FF0060"),
        ]
        bx = px+30; bw = pw-60; bh = 46
        by = py + 80
        for label, key, fill, fg, out in diffs:
            sub = "  (Checkpoints ON)" if key=="easy" else "  (Faster)" if key=="hard" else "  (No Mercy)" if key=="extreme" else ""
            d_key = key
            self._btn(bx, by, bw, bh, label+sub,
                      (lambda k: lambda: self.start_game(k))(d_key),
                      fill=fill, fg=fg, outline=out)
            by += bh + 10

        self._btn(bx, by+5, bw, 36, "← BACK",
                  self.show_main_menu,
                  fill="#111", fg="#aaa", outline="#555")

    # ── PAUSE OVERLAY ──────────────────────────────────
    def _draw_pause_overlay(self):
        c = self.canvas
        c.create_rectangle(0, 0, W, H,
                           fill="#00000088", outline="", tags="overlay")
        px, py, pw = self._panel(W//2-150, H//2-140, 300, 280, "PAUSED")

        bx = px+30; bw = pw-60; bh = 40; gap2 = 10
        by = py + 80
        for label, cmd, fill, fg, out in [
            ("▶  RESUME", self._toggle_pause, "#002244", "#00FFFF", "#00FFFF"),
            ("↺  RESTART", self.restart, "#222200", "#FFD700", "#FFD700"),
            ("⬅  MAIN MENU", self.show_main_menu, "#1a1a1a", "#fff", "#555"),
        ]:
            self._btn(bx, by, bw, bh, label, cmd, fill, fg, out)
            by += bh + gap2
        self.canvas.tag_raise("overlay")
        self.canvas.tag_raise("menu")

    def restart(self):
        self.canvas.delete("overlay")
        if self.game:
            self.start_game(self.game["difficulty"])

    # ── DEATH SCREEN ───────────────────────────────────
    def _show_death_screen(self):
        g = self.game
        if not g: return
        self._clear_menu(); self.screen = "death"
        c = self.canvas
        px, py, pw = self._panel(W//2-180, 100, 360, 360, "")

        c.create_text(W//2, py+40, text="YOU DIED",
                     fill="#FF4444", font=("Consolas", 26, "bold"), tags="menu")
        c.create_text(W//2, py+70, text="Better luck next time!",
                     fill="#ffffff55", font=("Consolas", 12), tags="menu")

        stats = [
            (f"Score", str(g["score"])),
            (f"Coins", str(g["coins"])),
            (f"Progress", f"{g['pct']}%"),
        ]
        sy = py + 105
        for label, val in stats:
            c.create_text(px+40, sy, text=label, anchor="w",
                         fill="#aaaaaa", font=("Consolas", 12), tags="menu")
            c.create_text(px+pw-40, sy, text=val, anchor="e",
                         fill="#00FFFF", font=("Consolas", 12, "bold"),
                         tags="menu")
            c.create_line(px+30, sy+14, px+pw-30, sy+14,
                         fill="#ffffff22", tags="menu")
            sy += 34

        bx = px+30; bw = pw-60; bh = 40
        by = py + 240
        self._btn(bx, by, bw, bh, "↺  TRY AGAIN",
                  lambda: self.start_game(g["difficulty"]),
                  fill="#002244", fg="#00FFFF", outline="#00FFFF")
        self._btn(bx, by+bh+10, bw, bh, "⬅  MENU",
                  self.show_main_menu,
                  fill="#111", fg="#aaa", outline="#555")

    # ── WIN SCREEN ─────────────────────────────────────
    def _show_win_screen(self):
        g = self.game
        if not g: return
        self._clear_menu(); self.screen = "win"
        c = self.canvas
        rank = "S" if g["gems"]>5 else "A" if g["coins"]>10 else "B" if g["score"]>200 else "C"
        medal = {"S":"🏆","A":"🥇","B":"🥈","C":"🥉"}[rank]

        px, py, pw = self._panel(W//2-180, 80, 360, 400, "")
        c.create_text(W//2, py+38, text=f"{medal}  LEVEL COMPLETE!",
                     fill="#FFD700", font=("Consolas", 20, "bold"), tags="menu")

        stats = [
            ("Score", str(g["score"])),
            ("Coins", str(g["coins"])),
            ("Gems",  str(g["gems"])),
            ("Rank",  rank),
            ("Best",  str(self.save["best"])),
        ]
        sy = py + 90
        for label, val in stats:
            c.create_text(px+40, sy, text=label, anchor="w",
                         fill="#aaaaaa", font=("Consolas", 12), tags="menu")
            c.create_text(px+pw-40, sy, text=val, anchor="e",
                         fill="#00FFFF", font=("Consolas", 12, "bold"),
                         tags="menu")
            c.create_line(px+30, sy+14, px+pw-30, sy+14,
                         fill="#ffffff22", tags="menu")
            sy += 30

        bx = px+30; bw = pw-60; bh = 40
        by = py + 260
        self._btn(bx, by, bw, bh, "▶  PLAY AGAIN",
                  self.show_level_select,
                  fill="#002200", fg="#00FF88", outline="#00FF88")
        self._btn(bx, by+bh+10, bw, bh, "⬅  MENU",
                  self.show_main_menu,
                  fill="#111", fg="#aaa", outline="#555")

    # ── HOW TO PLAY ────────────────────────────────────
    def show_howto(self):
        self._clear_menu(); self.screen = "howto"
        c = self.canvas
        px, py, pw = self._panel(W//2-220, 60, 440, 440, "HOW TO PLAY", "#00FFFF")

        lines = [
            "Your cube moves automatically.",
            "Press SPACE or ↑ to jump.",
            "Press SPACE again mid-air to double-jump.",
            "Avoid spikes ▲, ceiling spikes, and walls.",
            "Collect coins ● (+10 pts) and gems ◆ (+25 pts).",
            "Portals: FAST/SLOW speed, FLIP gravity.",
            "Checkpoints CP save progress (Easy mode).",
            "Reach FINISH to complete the level!",
            "",
            "Ranks: S=5+ gems  A=10+ coins  B=200+ score",
        ]
        ty = py + 75
        for line in lines:
            if line:
                c.create_text(px+30, ty, text="▸ "+line, anchor="w",
                             fill="#aaddff", font=("Consolas", 11), tags="menu")
            ty += 30

        self._btn(px+30, py+390, pw-60, 36, "← BACK",
                  self.show_main_menu,
                  fill="#111", fg="#00FFFF", outline="#00FFFF")

    # ── SKINS ──────────────────────────────────────────
    def show_skins(self):
        self._clear_menu(); self.screen = "skins"
        c = self.canvas
        px, py, pw = self._panel(W//2-240, 60, 480, 460, "CUBE SKINS", "#FF00FF")

        c.create_text(W//2, py+65,
                     text=f"Your Coins: {self.save['coins']}",
                     fill="#FFD700", font=("Consolas", 11), tags="menu")

        cols = 4; cell = 95
        sx0 = px + 30; sy0 = py + 90
        for i, skin in enumerate(SKINS):
            col_i = i % cols; row_i = i // cols
            bx = sx0 + col_i * cell; by = sy0 + row_i * 105
            locked = i not in self.save["unlocked"]
            selected = self.save["skin"] == i
            border = "#00FFFF" if selected else ("#FF00FF" if not locked else "#444")
            fill = hex_alpha(skin["color"], 0.15) if not locked else "#111"
            tag = f"skin_{i}"
            c.create_rectangle(bx, by, bx+80, by+80,
                               fill=fill, outline=border,
                               width=3 if selected else 1, tags=("menu", tag))
            if locked:
                c.create_text(bx+40, by+30, text="🔒",
                             font=("Arial", 18), tags=("menu", tag))
                c.create_text(bx+40, by+58, text=f"{skin['cost']}🪙",
                             fill="#888", font=("Consolas", 9), tags=("menu", tag))
            else:
                c.create_oval(bx+20, by+15, bx+60, by+55,
                             fill=skin["color"], outline="#fff",
                             width=1, tags=("menu", tag))
                c.create_text(bx+40, by+68, text=skin["name"],
                             fill="#aaa", font=("Consolas", 9), tags=("menu", tag))
            def on_skin_click(e, idx=i):
                sk = SKINS[idx]
                if idx not in self.save["unlocked"]:
                    if self.save["coins"] >= sk["cost"]:
                        self.save["coins"] -= sk["cost"]
                        self.save["unlocked"].append(idx)
                        write_save(self.save)
                        self._unlock("buy_skin")
                        self.show_skins()
                else:
                    self.save["skin"] = idx
                    write_save(self.save)
                    self.show_skins()
            c.tag_bind(tag, "<Button-1>", on_skin_click)

        self._btn(px+30, py+400, pw-60, 36, "← BACK",
                  self.show_main_menu,
                  fill="#111", fg="#FF00FF", outline="#FF00FF")

    # ── ACHIEVEMENTS ───────────────────────────────────
    def show_achievements(self):
        self._clear_menu(); self.screen = "achievements"
        c = self.canvas
        px, py, pw = self._panel(W//2-220, 60, 440, 460, "ACHIEVEMENTS", "#FFD700")

        ay = py + 80
        done_count = sum(1 for a in ACHIEVEMENTS if self.save["ach"].get(a["id"]))
        c.create_text(W//2, ay-15,
                     text=f"{done_count}/{len(ACHIEVEMENTS)} unlocked",
                     fill="#ffffff55", font=("Consolas", 11), tags="menu")
        ay += 10

        for ach in ACHIEVEMENTS:
            done = self.save["ach"].get(ach["id"])
            bg = "#002211" if done else "#111"
            out = "#00FF88" if done else "#333"
            fg = "#00FF88" if done else "#555"
            c.create_rectangle(px+20, ay, px+pw-20, ay+38,
                               fill=bg, outline=out, width=1, tags="menu")
            c.create_text(px+35, ay+12, text=ach["name"], anchor="w",
                         fill=fg, font=("Consolas", 11, "bold"), tags="menu")
            c.create_text(px+35, ay+26, text=ach["desc"], anchor="w",
                         fill="#666" if not done else "#aaa",
                         font=("Consolas", 9), tags="menu")
            if done:
                c.create_text(px+pw-30, ay+19, text="✓",
                             fill="#00FF88", font=("Consolas", 14, "bold"),
                             tags="menu")
            ay += 44

        self._btn(px+20, py+406, pw-40, 36, "← BACK",
                  self.show_main_menu,
                  fill="#111", fg="#FFD700", outline="#FFD700")


# ─── ENTRY POINT ──────────────────────────────────────
def main():
    root = tk.Tk()
    root.title("Neon Dash")
    app = NeonDash(root)
    root.mainloop()

if __name__ == "__main__":
    main()
