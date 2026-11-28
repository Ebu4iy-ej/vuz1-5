"""Cartoon-style drawing primitives and spring motion for the visual layer only."""
import math
import tkinter as tk

INK = "#26334b"
PAPER = "#fff8ec"
PAPER_EDGE = "#e5dac8"
TEAL = "#57c7c1"
CORAL = "#fa806f"
YELLOW = "#f4c767"
LAVENDER = "#b5a2ef"
MINT = "#9bd9b7"
SKY = "#91c8ed"
GLASS = "#dff3f3"
WHITE = "#fffdf8"
SHADOW = "#d8cdbb"


def stage(canvas, title=None, subtitle=None):
    """Paint a calm paper-like stage with a hand-drawn frame."""
    canvas.configure(bg=PAPER)
    width = int(float(canvas.cget("width")))
    height = int(float(canvas.cget("height")))
    canvas.create_rectangle(8, 8, width - 8, height - 8,
                            outline=PAPER_EDGE, width=3)
    for x, y in ((22, 22), (width - 22, 22), (22, height - 22), (width - 22, height - 22)):
        canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=SHADOW, outline="")
    if title:
        canvas.create_text(24, 20, anchor="nw", text=title.upper(),
                           fill=INK, font=("Helvetica", 9, "bold"))
    if subtitle:
        canvas.create_text(width - 22, 20, anchor="ne", text=subtitle,
                           fill="#758096", font=("Helvetica", 8))


def draw_confetti(canvas, x, y, scale=1.0, count=16, seed=7, tag="confetti"):
    """Deterministic confetti burst; safe to redraw on every animation frame."""
    import random
    rng = random.Random(seed)
    colors = (TEAL, CORAL, YELLOW, LAVENDER, MINT)
    for _ in range(count):
        dx = rng.uniform(-42, 42) * scale
        dy = rng.uniform(-28, 28) * scale
        size = rng.uniform(3, 6) * scale
        color = rng.choice(colors)
        canvas.create_oval(x + dx - size, y + dy - size,
                           x + dx + size, y + dy + size,
                           fill=color, outline=INK, width=1, tags=(tag,))


def draw_face(canvas, x, y, radius=12, mood="happy", blink=False, tag=None):
    """A small expressive face that can be used on nodes, bars, tiles and vehicles."""
    tags = (tag,) if tag else ()
    eye_y = y - radius * 0.12
    eye_dx = radius * 0.34
    if blink:
        for ex in (x - eye_dx, x + eye_dx):
            canvas.create_line(ex - radius * 0.12, eye_y,
                               ex + radius * 0.12, eye_y,
                               fill=INK, width=max(2, int(radius * 0.13)), tags=tags)
    else:
        for ex in (x - eye_dx, x + eye_dx):
            canvas.create_oval(ex - radius * 0.13, eye_y - radius * 0.17,
                               ex + radius * 0.13, eye_y + radius * 0.17,
                               fill=INK, outline="", tags=tags)
            canvas.create_oval(ex - radius * 0.05, eye_y - radius * 0.14,
                               ex + radius * 0.01, eye_y - radius * 0.06,
                               fill=WHITE, outline="", tags=tags)
    if mood == "focused":
        canvas.create_line(x - radius * 0.23, y + radius * 0.42,
                           x + radius * 0.23, y + radius * 0.42,
                           fill=INK, width=max(2, int(radius * 0.1)), tags=tags)
    elif mood == "surprised":
        canvas.create_oval(x - radius * 0.13, y + radius * 0.27,
                           x + radius * 0.13, y + radius * 0.53,
                           outline=INK, width=max(2, int(radius * 0.1)), tags=tags)
    else:
        canvas.create_arc(x - radius * 0.25, y + radius * 0.12,
                          x + radius * 0.25, y + radius * 0.56,
                          start=200, extent=140, style=tk.ARC,
                          outline=INK, width=max(2, int(radius * 0.12)), tags=tags)


def draw_mascot(canvas, x, y, scale=1.0, speech=None, blink=False,
                mood="happy", tag="mascot", confetti=False):
    """Draw the recurring friendly algorithm guide and its speech bubble."""
    canvas.delete(tag)
    s = scale
    tags = (tag,)
    # Little feet and arms give the mascot a soft, animated silhouette.
    canvas.create_line(x - 14*s, y + 25*s, x - 23*s, y + 38*s,
                       fill=INK, width=max(2, int(4*s)), capstyle=tk.ROUND, tags=tags)
    canvas.create_line(x + 14*s, y + 25*s, x + 23*s, y + 38*s,
                       fill=INK, width=max(2, int(4*s)), capstyle=tk.ROUND, tags=tags)
    canvas.create_line(x - 27*s, y + 2*s, x - 40*s, y + 12*s,
                       fill=INK, width=max(2, int(4*s)), capstyle=tk.ROUND, tags=tags)
    canvas.create_line(x + 27*s, y + 2*s, x + 40*s, y - 5*s,
                       fill=INK, width=max(2, int(4*s)), capstyle=tk.ROUND, tags=tags)
    canvas.create_oval(x - 34*s, y - 31*s, x + 34*s, y + 31*s,
                       fill=TEAL, outline=INK, width=max(2, int(4*s)), tags=tags)
    canvas.create_oval(x - 17*s, y - 39*s, x - 10*s, y - 29*s,
                       fill=YELLOW, outline=INK, width=max(1, int(2*s)), tags=tags)
    draw_face(canvas, x, y - 1*s, 20*s, mood=mood, blink=blink, tag=tag)
    # Cheeks.
    for cx in (x - 23*s, x + 23*s):
        canvas.create_oval(cx - 4*s, y + 8*s, cx + 4*s, y + 13*s,
                           fill=CORAL, outline="", tags=tags)
    if speech:
        bx, by = x - 132*s, y - 85*s
        bw, bh = 125*s, 48*s
        canvas.create_rectangle(bx, by, bx + bw, by + bh,
                                fill=WHITE, outline=INK, width=max(1, int(2.5*s)), tags=tags)
        canvas.create_polygon(x - 24*s, y - 30*s,
                              x - 16*s, y - 42*s,
                              x - 4*s, y - 34*s,
                              fill=WHITE, outline=INK, width=max(1, int(2*s)), tags=tags)
        canvas.create_text(bx + bw/2, by + bh/2, text=speech, width=bw - 12*s,
                           fill=INK, font=("Helvetica", max(6, int(9*s)), "bold"),
                           tags=tags)
    if confetti:
        draw_confetti(canvas, x, y - 28*s, scale=s, count=18, tag=tag)


def draw_bar_character(canvas, left, top, right, bottom, fill, label=None, tilt=0.0, index=None, blink=False):
    """A bar becomes a tiny person: outlined body, eyes, arms and shoes."""
    width = max(3, right - left)
    height = max(8, bottom - top)
    center = (left + right) / 2
    radius = min(width * 0.45, 10)
    canvas.create_rectangle(left + 1, top + radius * 0.45, right - 1, bottom - 5,
                            fill=fill, outline=INK, width=2)
    canvas.create_oval(center - radius, top - radius * 0.35,
                       center + radius, top + radius * 1.65,
                       fill=fill, outline=INK, width=2)
    if width >= 10 and height >= 24:
        draw_face(canvas, center, top + radius * 0.55, max(3, radius * 0.62),
                  mood="focused" if tilt else "happy", blink=blink)
    arm_y = min(bottom - 12, top + max(14, height * 0.48))
    lean = max(-1.0, min(1.0, tilt))
    arm_shift = lean * min(8, width * 0.35)
    if width >= 8:
        canvas.create_line(center - width * 0.35, arm_y,
                           center - width * 0.48 - arm_shift, arm_y + 7,
                           fill=INK, width=2, capstyle=tk.ROUND)
        canvas.create_line(center + width * 0.35, arm_y,
                           center + width * 0.48 + arm_shift, arm_y + 7,
                           fill=INK, width=2, capstyle=tk.ROUND)
    canvas.create_line(center - 2, bottom - 5, center - 5, bottom,
                       fill=INK, width=2, capstyle=tk.ROUND)
    canvas.create_line(center + 2, bottom - 5, center + 5, bottom,
                       fill=INK, width=2, capstyle=tk.ROUND)
    if label is not None and width >= 21 and height >= 28:
        canvas.create_text(center, min(bottom - 14, top + max(24, height * 0.68)),
                           text=str(label), fill=INK, font=("Helvetica", 8, "bold"))


def draw_train(canvas, x, y, letters, cell, matched=(), bad=None, found=False):
    """Draw the KMP sample as a little train whose cars slide beneath string S."""
    total = max(1, len(letters))
    wheel_y = y + cell - 1
    canvas.create_line(x - 34, wheel_y + 10, x + total*cell + 8, wheel_y + 10,
                       fill=INK, width=3)
    # Locomotive nose and cab.
    canvas.create_rectangle(x - 31, y + 4, x - 5, y + cell - 2,
                            fill=CORAL, outline=INK, width=3)
    canvas.create_polygon(x - 31, y + 4, x - 19, y - 5, x - 5, y + 4,
                          fill=YELLOW, outline=INK, width=2)
    canvas.create_oval(x - 27, wheel_y - 1, x - 19, wheel_y + 7, fill=INK, outline=WHITE, width=1)
    canvas.create_oval(x - 13, wheel_y - 1, x - 5, wheel_y + 7, fill=INK, outline=WHITE, width=1)
    canvas.create_oval(x - 27, y + 12, x - 19, y + 20, fill=YELLOW, outline=INK, width=1)
    for i, char in enumerate(letters):
        left = x + i*cell
        color = TEAL if i in matched else (CORAL if bad == i else YELLOW if found else WHITE)
        canvas.create_rectangle(left, y + 4, left + cell - 3, y + cell - 2,
                                fill=color, outline=INK, width=2)
        canvas.create_oval(left + 3, wheel_y - 1, left + 10, wheel_y + 6,
                           fill=INK, outline=WHITE, width=1)
        canvas.create_oval(left + cell - 14, wheel_y - 1, left + cell - 7, wheel_y + 6,
                           fill=INK, outline=WHITE, width=1)
        canvas.create_text(left + (cell - 3)/2, y + cell/2,
                           text=char, fill=INK, font=("Courier", max(8, int(cell*0.42)), "bold"))
        if cell >= 25:
            draw_face(canvas, left + (cell - 3)/2, y + 8, max(3, cell*0.11), mood="happy")
    canvas.create_text(x - 26, y + cell + 24, text="образец T", fill=INK,
                       font=("Helvetica", 8, "bold"))


def draw_carousel(canvas, letters, target, angle=0.0, success=False):
    """Circular shift visualized as a rotating carousel of character seats."""
    width = int(float(canvas.cget("width")))
    height = int(float(canvas.cget("height")))
    cx, cy = width * 0.5, height * 0.51
    radius = min(width * 0.19, height * 0.36, 138)
    canvas.create_oval(cx - radius - 19, cy - radius - 19,
                       cx + radius + 19, cy + radius + 19,
                       outline=INK, width=8)
    canvas.create_oval(cx - radius - 10, cy - radius - 10,
                       cx + radius + 10, cy + radius + 10,
                       outline=YELLOW, width=4)
    for i, char in enumerate(letters):
        theta = angle + 2*math.pi*i/max(1, len(letters)) - math.pi/2
        px, py = cx + radius*math.cos(theta), cy + radius*math.sin(theta)
        size = min(29, max(17, 220/max(1, len(letters))))
        color = MINT if success else (TEAL if i % 2 == 0 else YELLOW)
        canvas.create_line(cx, cy, px, py, fill="#c8bda9", width=2)
        canvas.create_oval(px-size, py-size, px+size, py+size,
                           fill=color, outline=INK, width=3)
        canvas.create_text(px, py, text=char, fill=INK,
                           font=("Courier", max(9, int(size*0.9)), "bold"))
        if size >= 20:
            draw_face(canvas, px, py - size*0.48, size*0.28, mood="happy")
    canvas.create_oval(cx - 48, cy - 48, cx + 48, cy + 48,
                       fill=CORAL if success else WHITE, outline=INK, width=4)
    canvas.create_text(cx, cy - 7, text="SHIFT", fill=INK,
                       font=("Helvetica", 11, "bold"))
    canvas.create_text(cx, cy + 13, text="↻", fill=INK,
                       font=("Helvetica", 19, "bold"))
    canvas.create_text(cx, height - 31, text="ЦЕЛЬ T:  " + target,
                       fill=INK, font=("Courier", 13, "bold"))
    if success:
        draw_confetti(canvas, cx, cy - radius - 18, count=22, seed=13)


def draw_glass_stack(canvas, x, y, width, height, symbols, indices=None, falling=None, falling_symbol=")"):
    """A transparent tube with bracket pieces stacked from bottom to top."""
    canvas.create_rectangle(x + 12, y + 12, x + width - 12, y + height - 12,
                            fill=GLASS, outline="#73aeba", width=4)
    canvas.create_oval(x + 12, y, x + width - 12, y + 24,
                       fill="#effbfa", outline="#73aeba", width=4)
    canvas.create_arc(x + 12, y + height - 24, x + width - 12, y + height + 12,
                      start=180, extent=180, style=tk.ARC,
                      outline="#73aeba", width=4)
    canvas.create_text(x + width/2, y - 13, text="СТЕК",
                       fill=INK, font=("Helvetica", 10, "bold"))
    slot_h = 27
    visible = symbols[-max(1, int((height - 44)/slot_h)):]
    for i, symbol in enumerate(visible):
        yy = y + height - 34 - i*slot_h
        idx = indices[-len(visible) + i] if indices and len(indices) >= len(visible) else i
        color = YELLOW if symbol == "(" else CORAL
        canvas.create_rectangle(x + 35, yy - 10, x + width - 35, yy + 11,
                                fill=color, outline=INK, width=2)
        canvas.create_text(x + width/2, yy, text=f"{symbol}   {idx}",
                           fill=INK, font=("Courier", 10, "bold"))
    if falling is not None:
        yy = max(y + 28, min(y + height - 44, falling))
        canvas.create_oval(x + width/2 - 13, yy - 13, x + width/2 + 13, yy + 13,
                           fill=CORAL, outline=INK, width=3)
        canvas.create_text(x + width/2, yy, text=falling_symbol, fill=INK,
                           font=("Courier", 13, "bold"))


def draw_node(canvas, x, y, radius, fill, label, mood="happy", square=False, blink=False):
    """A bold outlined tree/graph node with a tiny readable face."""
    if square:
        canvas.create_rectangle(x-radius, y-radius, x+radius, y+radius,
                                fill=fill, outline=INK, width=4)
    else:
        canvas.create_oval(x-radius, y-radius, x+radius, y+radius,
                           fill=fill, outline=INK, width=4)
    if radius >= 12:
        draw_face(canvas, x, y - 4, min(10, radius*0.48), mood=mood, blink=blink)
        canvas.create_text(x, y + radius*0.48, text=str(label), fill=INK,
                           font=("Helvetica", max(7, int(radius*0.55)), "bold"))
    else:
        canvas.create_text(x, y, text=str(label), fill=INK,
                           font=("Helvetica", max(6, int(radius*0.8)), "bold"))


def draw_truck(canvas, x, y, scale=1.0, label="ЕГЭ"):
    """A tiny exam-delivery truck with outlined cargo, a face and bouncing wheels."""
    s = scale
    canvas.create_rectangle(x - 29*s, y - 13*s, x + 12*s, y + 12*s,
                            fill=YELLOW, outline=INK, width=max(2, int(3*s)))
    canvas.create_rectangle(x + 12*s, y - 7*s, x + 29*s, y + 12*s,
                            fill=CORAL, outline=INK, width=max(2, int(3*s)))
    canvas.create_polygon(x + 12*s, y - 7*s, x + 21*s, y - 17*s,
                          x + 29*s, y - 7*s, fill=CORAL, outline=INK, width=2)
    canvas.create_text(x - 8*s, y, text=label, fill=INK,
                       font=("Helvetica", max(6, int(8*s)), "bold"))
    draw_face(canvas, x + 21*s, y - 1*s, 7*s, mood="focused")
    for wx in (x - 18*s, x + 21*s):
        canvas.create_oval(wx - 7*s, y + 7*s, wx + 7*s, y + 21*s,
                           fill=INK, outline=WHITE, width=2)
        canvas.create_oval(wx - 2*s, y + 12*s, wx + 2*s, y + 16*s,
                           fill=WHITE, outline="")


class SpringAnimator:
    """Small damped spring integrator for smooth canvas-object motion."""
    def __init__(self, widget, redraw, stiffness=0.22, damping=0.70):
        self.widget = widget
        self.redraw = redraw
        self.stiffness = stiffness
        self.damping = damping
        self.values = {}
        self.targets = {}
        self.velocities = {}
        self.job = None

    def reset(self):
        if self.job is not None:
            try:
                self.widget.after_cancel(self.job)
            except tk.TclError:
                pass
        self.job = None
        self.values.clear()
        self.targets.clear()
        self.velocities.clear()

    def to(self, key, target, seed=None):
        target = float(target)
        if key not in self.values:
            self.values[key] = float(target if seed is None else seed)
            self.velocities[key] = 0.0
        self.targets[key] = target
        if abs(target - self.values[key]) > 0.6 or abs(self.velocities[key]) > 0.4:
            self._schedule()
        else:
            self.values[key] = target
            self.velocities[key] = 0.0
        return self.values[key]

    def velocity(self, key):
        return self.velocities.get(key, 0.0)

    def _schedule(self):
        if self.job is None:
            try:
                self.job = self.widget.after(16, self._tick)
            except tk.TclError:
                self.job = None

    def _tick(self):
        self.job = None
        moving = False
        for key, target in tuple(self.targets.items()):
            value = self.values.get(key, target)
            velocity = self.velocities.get(key, 0.0)
            velocity = (velocity + (target - value) * self.stiffness) * self.damping
            value += velocity
            if abs(target - value) < 0.45 and abs(velocity) < 0.45:
                value, velocity = target, 0.0
            else:
                moving = True
            self.values[key] = value
            self.velocities[key] = velocity
        if moving:
            self._schedule()
        try:
            self.redraw()
        except tk.TclError:
            self.reset()
