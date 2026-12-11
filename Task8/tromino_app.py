"""
Task 8 - Colored Tromino Tiling  (EED461)
Technique: Divide and Conquer
"""

import random
import sys
import tkinter as tk
from tkinter import ttk, messagebox

sys.setrecursionlimit(10000)

COLORS = {0: "#ff6b6b", 1: "#4dabf7", 2: "#51cf66"}   # red, blue, green
COLOR_NAMES = {0: "Red", 1: "Blue", 2: "Green"}



class Tromino:

    def __init__(self, cells):
        self.cells = cells
        self.color = None

    def __repr__(self):
        return f"Tromino(cells={self.cells}, color={COLOR_NAMES.get(self.color)})"


def tile_divide_and_conquer(size, top, left, hole_r, hole_c, out):
  
    if size == 2:
        out.append(Tromino([(r, c)
                            for r in (top, top + 1)
                            for c in (left, left + 1)
                            if (r, c) != (hole_r, hole_c)]))
        return

    half = size // 2
    mid_r, mid_c = top + half, left + half

    # the 4 central cells 
    centre = {
        (0, 0): (mid_r - 1, mid_c - 1),   # top-left quadrant
        (0, 1): (mid_r - 1, mid_c),       # top-right quadrant
        (1, 0): (mid_r,     mid_c - 1),   # bottom-left quadrant
        (1, 1): (mid_r,     mid_c),       # bottom-right quadrant
    }
    hole_q = (0 if hole_r < mid_r else 1, 0 if hole_c < mid_c else 1)

    # central tromino = the 3 centre cells in the quadrants without the hole
    centre_cells = [cell for q, cell in centre.items() if q != hole_q]
    out.append(Tromino(centre_cells))

    # recurse on every quadrant
    for q, (q_top, q_left) in {
        (0, 0): (top, left),
        (0, 1): (top, mid_c),
        (1, 0): (mid_r, left),
        (1, 1): (mid_r, mid_c),
    }.items():
        if q == hole_q:
            tile_divide_and_conquer(half, q_top, q_left, hole_r, hole_c, out)
        else:
            hr, hc = centre[q]
            tile_divide_and_conquer(half, q_top, q_left, hr, hc, out)


def build_adjacency(tiles, n_cells):
    """Graph whose vertices are trominoes; edge = they share a side."""
    owner = {}
    for i, t in enumerate(tiles):
        for cell in t.cells:
            owner[cell] = i
    adj = [set() for _ in tiles]
    for (r, c), i in owner.items():
        for dr, dc in ((1, 0), (0, 1)):
            j = owner.get((r + dr, c + dc))
            if j is not None and j != i:
                adj[i].add(j)
                adj[j].add(i)
    return adj


def color_tiles(tiles, adj):
    m = len(tiles)
    color = [-1] * m
    # sat[v][k] = number of coloured neighbours of v using colour k
    sat = [[0, 0, 0] for _ in range(m)]

    def pick_vertex():
        best, best_key = -1, None
        for v in range(m):
            if color[v] == -1:
                used = sum(1 for k in range(3) if sat[v][k] > 0)
                key = (used, len(adj[v]))
                if best_key is None or key > best_key:
                    best, best_key = v, key
        return best

    def assign(v, k):
        color[v] = k
        for u in adj[v]:
            sat[u][k] += 1

    def unassign(v):
        k = color[v]
        color[v] = -1
        for u in adj[v]:
            sat[u][k] -= 1

    # explicit stack of (vertex, list-of-colours-still-to-try)
    stack = []
    colored = 0
    while colored < m:
        v = pick_vertex()
        options = [k for k in range(3) if sat[v][k] == 0]
        stack.append((v, options))
        # try to assign; if impossible, backtrack
        while stack:
            v, options = stack[-1]
            if color[v] != -1:
                unassign(v)
                colored -= 1
            if options:
                k = options.pop(0)
                assign(v, k)
                colored += 1
                break
            stack.pop()
        else:
            raise RuntimeError("No valid 3-colouring found")

    for t, k in zip(tiles, color):
        t.color = k


def tileTromino(n, missingRow, missingCol):
    if n < 2:
        raise ValueError("n must be greater than 1")
    size = 2 ** n
    if not (0 <= missingRow < size and 0 <= missingCol < size):
        raise ValueError("missing square outside the board")
    tiles = []
    tile_divide_and_conquer(size, 0, 0, missingRow, missingCol, tiles)
    adj = build_adjacency(tiles, size * size)
    color_tiles(tiles, adj)
    return tiles


def verify(n, missingRow, missingCol, tiles):
    """Independent checker: coverage, L-shape, colours, adjacency."""
    size = 2 ** n
    seen = {}
    for i, t in enumerate(tiles):
        if len(t.cells) != 3:
            return False
        rs = {r for r, _ in t.cells}
        cs = {c for _, c in t.cells}
        if len(rs) != 2 or len(cs) != 2:          # fits in a 2x2 box -> L shape
            return False
        for cell in t.cells:
            if cell in seen or cell == (missingRow, missingCol):
                return False
            seen[cell] = i
    if len(seen) != size * size - 1:
        return False
    for (r, c), i in seen.items():
        for dr, dc in ((1, 0), (0, 1)):
            j = seen.get((r + dr, c + dc))
            if j is not None and j != i and tiles[i].color == tiles[j].color:
                return False
    return all(t.color in (0, 1, 2) for t in tiles)


# ----------------------------------------------------------------------
#  GUI
# ----------------------------------------------------------------------
BG = "#141a2e"          # window background
PANEL = "#1f2745"       # panels / cards
PANEL_LIGHT = "#2a3560"
ACCENT = "#7c5cff"
TEXT = "#e8ecff"
MUTED = "#9aa4d1"
CELL_A = "#232c4f"      # checkerboard shades for empty squares
CELL_B = "#1c2443"
GOLD = "#ffd43b"
MAX_N = 6              # largest n accepted (64 x 64 board)


def shade(hex_color, factor):
    """Lighten (factor>1) or darken (factor<1) a #rrggbb color."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    f = lambda v: max(0, min(255, int(v * factor if factor < 1
                                      else v + (255 - v) * (factor - 1))))
    return "#%02x%02x%02x" % (f(r), f(g), f(b))


class App(tk.Tk):
    CANVAS = 300

    def __init__(self):
        super().__init__()
        self.title("Colored Tromino Tiling - Divide and Conquer")
        self.configure(bg=BG)
        self.resizable(False, False)

        self.n = 3
        self.missing = None
        self.tiles = []
        self.anim_job = None

        self._style()
        self._build_widgets()
        self.new_board()

    # ---------------- layout ----------------
    def _style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("App.TButton", font=("Segoe UI", 11, "bold"),
                     padding=(14, 7), background=PANEL_LIGHT,
                     foreground=TEXT, borderwidth=0, focusthickness=0)
        st.map("App.TButton", background=[("active", "#3a4880")])
        st.configure("Accent.TButton", font=("Segoe UI", 11, "bold"),
                     padding=(18, 7), background=ACCENT,
                     foreground="white", borderwidth=0, focusthickness=0)
        st.map("Accent.TButton", background=[("active", "#8f73ff")])
        st.configure("App.TCombobox", fieldbackground=PANEL_LIGHT,
                     background=PANEL_LIGHT, foreground=TEXT,
                     arrowcolor=TEXT, borderwidth=0, padding=5)
        st.map("App.TCombobox", fieldbackground=[("readonly", PANEL_LIGHT)],
               foreground=[("readonly", TEXT)])
        self.option_add("*TCombobox*Listbox.background", PANEL_LIGHT)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)

    def _build_widgets(self):
        # title
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=20, pady=(16, 4))
        tk.Label(header, text="Colored Tromino Tiling", bg=BG, fg=TEXT,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Divide & Conquer  |  3 colors  |  "
                              "pick a board size, choose the missing square, solve",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")

        # controls card
        bar = tk.Frame(self, bg=PANEL)
        bar.pack(fill="x", padx=20, pady=(10, 8), ipady=8)
        tk.Label(bar, text="Enter n:", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left", padx=(14, 6))
        self.n_var = tk.StringVar(value="3")
        self.entry = tk.Entry(bar, textvariable=self.n_var, width=4,
                              justify="center", font=("Segoe UI", 12, "bold"),
                              bg=PANEL_LIGHT, fg=TEXT, insertbackground=TEXT,
                              relief="flat", highlightthickness=1,
                              highlightbackground=PANEL_LIGHT,
                              highlightcolor=ACCENT)
        self.entry.pack(side="left", ipady=4)
        self.entry.bind("<Return>", lambda e: self.new_board())
        self.size_label = tk.Label(bar, text="", bg=PANEL, fg=MUTED,
                                   font=("Segoe UI", 10), width=16, anchor="w")
        self.size_label.pack(side="left", padx=(8, 6))
        ttk.Button(bar, text="Set", style="App.TButton",
                   command=self.new_board).pack(side="left", padx=(0, 8))

        ttk.Button(bar, text="Random square", style="App.TButton",
                   command=self.random_square).pack(side="left", padx=4)
        ttk.Button(bar, text="Solve", style="Accent.TButton",
                   command=self.solve).pack(side="left", padx=4)
        ttk.Button(bar, text="Reset", style="App.TButton",
                   command=self.new_board).pack(side="left", padx=4)

        # board with a glowing frame
        frame = tk.Frame(self, bg=ACCENT, padx=3, pady=3)
        frame.pack(padx=20, pady=4)
        self.canvas = tk.Canvas(frame, width=self.CANVAS, height=self.CANVAS,
                                bg=CELL_B, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)

        # status + legend card
        card = tk.Frame(self, bg=PANEL)
        card.pack(fill="x", padx=20, pady=(8, 16))
        self.status = tk.StringVar()
        tk.Label(card, textvariable=self.status, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11), wraplength=self.CANVAS - 20,
                 justify="left").pack(anchor="w", padx=14, pady=(10, 6))
        legend = tk.Frame(card, bg=PANEL)
        legend.pack(anchor="w", padx=14, pady=(0, 10))
        for k in range(3):
            tk.Label(legend, text="  ", bg=COLORS[k]).pack(side="left", padx=(0, 4))
            tk.Label(legend, text=COLOR_NAMES[k], bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 10)).pack(side="left", padx=(0, 16))
        tk.Label(legend, text="  ", bg="black", highlightthickness=2,
                 highlightbackground=GOLD).pack(side="left", padx=(0, 4))
        tk.Label(legend, text="Missing square", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left")

    # ---------------- helpers ----------------
    @property
    def size(self):
        return 2 ** self.n

    @property
    def cell(self):
        return self.CANVAS / self.size

    def cancel_animation(self):
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None

    # ---------------- actions ----------------
    def new_board(self):
        self.cancel_animation()
        try:
            n = int(self.n_var.get().strip())
            if not 2 <= n <= MAX_N:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid n",
                                 f"Please enter a whole number n with "
                                 f"2 <= n <= {MAX_N}  (board = 2^n x 2^n).")
            self.n_var.set(str(self.n))
            n = self.n
        self.n = n
        self.size_label.config(text=f"= {self.size} x {self.size} board")
        self.missing = None
        self.tiles = []
        self.draw_board()
        self.status.set(f"Board {self.size} x {self.size}: click a square to "
                        f"choose the missing one (or press 'Random square').")

    def random_square(self):
        self.cancel_animation()
        self.tiles = []
        self.missing = (random.randrange(self.size), random.randrange(self.size))
        self.draw_board()
        self.status.set(f"Missing square = (row {self.missing[0]}, "
                        f"col {self.missing[1]}). Press 'Solve'.")

    def on_click(self, event):
        c = int(event.x // self.cell)
        r = int(event.y // self.cell)
        if not (0 <= r < self.size and 0 <= c < self.size):
            return
        self.cancel_animation()
        self.tiles = []
        self.missing = (r, c)
        self.draw_board()
        self.status.set(f"Missing square = (row {r}, col {c}). Press 'Solve'.")

    def solve(self):
        if self.missing is None:
            messagebox.showinfo("Choose a square",
                                "Click a square on the board first "
                                "(or press 'Random square').")
            return
        self.cancel_animation()
        r, c = self.missing
        self.tiles = tileTromino(self.n, r, c)
        ok = verify(self.n, r, c, self.tiles)
        self.draw_board()
        msg = (f"Done: {len(self.tiles)} trominoes placed, 3 colors used, "
               f"valid = {ok}.")
        self.status.set("Placing trominoes ...")
        self.animate_tiles(0, msg)

    def animate_tiles(self, i, msg):
        if i >= len(self.tiles):
            self.anim_job = None
            self.status.set(msg)
            return
        step = max(1, len(self.tiles) // 120)       # keep animation short
        nxt = min(i + step, len(self.tiles))
        for j in range(i, nxt):
            self.draw_tile(self.tiles[j])
        self.anim_job = self.after(25, self.animate_tiles, nxt, msg)

    # ---------------- drawing ----------------
    def draw_board(self):
        cv, s, w = self.canvas, self.size, self.cell
        cv.delete("all")
        for r in range(s):
            for c in range(s):
                cv.create_rectangle(c * w, r * w, (c + 1) * w, (r + 1) * w,
                                    fill=CELL_A if (r + c) % 2 == 0 else CELL_B,
                                    outline="")
        if self.missing:
            r, c = self.missing
            p = max(1, w * 0.08)
            cv.create_rectangle(c * w, r * w, (c + 1) * w, (r + 1) * w,
                                fill="black", outline="")
            cv.create_rectangle(c * w + p, r * w + p, (c + 1) * w - p,
                                (r + 1) * w - p, fill="", outline=GOLD,
                                width=max(2, w * 0.08))

    def draw_tile(self, t):
        cv, w = self.canvas, self.cell
        cells = set(t.cells)
        base = COLORS[t.color]
        light, dark = shade(base, 1.35), shade(base, 0.6)
        g = max(1, w * 0.06)                       # small gap between tiles
        for r, c in t.cells:
            x0, y0, x1, y1 = c * w, r * w, (c + 1) * w, (r + 1) * w
            # extend towards neighbouring cells of the same tromino (no seams)
            ex0 = x0 + (0 if (r, c - 1) in cells else g)
            ey0 = y0 + (0 if (r - 1, c) in cells else g)
            ex1 = x1 - (0 if (r, c + 1) in cells else g)
            ey1 = y1 - (0 if (r + 1, c) in cells else g)
            cv.create_rectangle(ex0, ey0, ex1, ey1, fill=base, outline="")
            # shading: light top/left edge, dark bottom/right edge
            b = max(1, w * 0.07)
            if (r - 1, c) not in cells:
                cv.create_rectangle(ex0, ey0, ex1, ey0 + b, fill=light, outline="")
            if (r, c - 1) not in cells:
                cv.create_rectangle(ex0, ey0, ex0 + b, ey1, fill=light, outline="")
            if (r + 1, c) not in cells:
                cv.create_rectangle(ex0, ey1 - b, ex1, ey1, fill=dark, outline="")
            if (r, c + 1) not in cells:
                cv.create_rectangle(ex1 - b, ey0, ex1, ey1, fill=dark, outline="")


# ----------------------------------------------------------------------
if __name__ == "__main__":
    App().mainloop()