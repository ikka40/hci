import math
import copy
import tkinter as tk
from tkinter import colorchooser

CANVAS_W = 900
CANVAS_H = 560
ROTATE_STEP = 15
NUDGE = 5
COPY_OFFSET = 20

TOOLS = [
    ("Select / Move", "select"),
    ("Line", "line"),
    ("Rectangle", "rect"),
    ("Oval", "oval"),
    ("Pencil", "pencil"),
    ("Rotate", "rotate"),
]

CURSORS = {
    "select": "fleur",
    "line": "crosshair",
    "rect": "crosshair",
    "oval": "crosshair",
    "pencil": "pencil",
    "rotate": "exchange",
}

HINTS = {
    "select": "Click a shape to select it, then drag to move it.",
    "line": "Press and drag to draw a line.",
    "rect": "Press and drag to draw a rectangle.",
    "oval": "Press and drag to draw an oval.",
    "pencil": "Hold the mouse button and draw freely.",
    "rotate": "Click a shape and drag around it to rotate it.",
}


class DrawingApp:
    def __init__(self, root):
        self.root = root
        root.title("Mini Drawing Package")

        self.tool = tk.StringVar(value="select")
        self.fill_on = tk.BooleanVar(value=False)
        self.line_width = tk.IntVar(value=2)
        self.color = "#1f4e9c"

        self.shapes = []
        self.item_map = {}
        self.selected = None
        self.undo_stack = []

        self.start = None
        self.last = None
        self.temp_item = None
        self.pencil_pts = []
        self.rotate_last_angle = 0
        self.undo_saved = False

        self.build_ui()
        self.bind_keys()
        self.on_tool_change()

    # ---------- interface ----------

    def build_ui(self):
        bar = tk.Frame(self.root, padx=6, pady=6)
        bar.pack(side=tk.TOP, fill=tk.X)

        for label, value in TOOLS:
            tk.Radiobutton(
                bar, text=label, variable=self.tool, value=value,
                indicatoron=0, padx=8, pady=3, command=self.on_tool_change
            ).pack(side=tk.LEFT, padx=1)

        tk.Frame(bar, width=12).pack(side=tk.LEFT)

        tk.Button(bar, text="Copy", command=self.copy_selected).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Delete", command=self.delete_selected).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Rotate -15", command=lambda: self.rotate_selected(-ROTATE_STEP)).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Rotate +15", command=lambda: self.rotate_selected(ROTATE_STEP)).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=1)

        tk.Frame(bar, width=12).pack(side=tk.LEFT)

        self.color_btn = tk.Button(bar, text="Colour", width=7, bg=self.color, fg="white",
                                   command=self.pick_color)
        self.color_btn.pack(side=tk.LEFT, padx=1)
        tk.Checkbutton(bar, text="Fill", variable=self.fill_on,
                       command=self.apply_style_to_selected).pack(side=tk.LEFT, padx=4)
        tk.Label(bar, text="Width").pack(side=tk.LEFT)
        tk.Scale(bar, from_=1, to=12, orient=tk.HORIZONTAL, length=90, showvalue=False,
                 variable=self.line_width,
                 command=lambda _v: self.apply_style_to_selected()).pack(side=tk.LEFT)

        self.canvas = tk.Canvas(self.root, width=CANVAS_W, height=CANVAS_H,
                                bg="white", highlightthickness=1, highlightbackground="#999")
        self.canvas.pack(padx=6, pady=(0, 6))

        self.status = tk.Label(self.root, anchor="w", relief=tk.SUNKEN, padx=6)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def bind_keys(self):
        r = self.root
        r.bind("<Delete>", lambda e: self.delete_selected())
        r.bind("<BackSpace>", lambda e: self.delete_selected())
        r.bind("<Control-d>", lambda e: self.copy_selected())
        r.bind("<Control-z>", lambda e: self.undo())
        r.bind("<bracketleft>", lambda e: self.rotate_selected(-ROTATE_STEP))
        r.bind("<bracketright>", lambda e: self.rotate_selected(ROTATE_STEP))
        r.bind("<Escape>", lambda e: self.select(None))
        r.bind("<Left>", lambda e: self.nudge(-NUDGE, 0))
        r.bind("<Right>", lambda e: self.nudge(NUDGE, 0))
        r.bind("<Up>", lambda e: self.nudge(0, -NUDGE))
        r.bind("<Down>", lambda e: self.nudge(0, NUDGE))

    def set_status(self, text):
        self.status.config(text=text)

    def on_tool_change(self):
        t = self.tool.get()
        self.canvas.config(cursor=CURSORS[t])
        self.set_status(HINTS[t] + "   |   Ctrl+D copy, Del delete, [ ] rotate, Ctrl+Z undo")

    def pick_color(self):
        chosen = colorchooser.askcolor(color=self.color, title="Pick a colour")[1]
        if chosen:
            self.color = chosen
            self.color_btn.config(bg=chosen)
            self.apply_style_to_selected()

    # ---------- geometry helpers ----------

    def build_points(self, kind, x0, y0, x1, y1):
        if kind == "line":
            return [x0, y0, x1, y1]
        if kind == "rect":
            return [x0, y0, x1, y0, x1, y1, x0, y1]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = abs(x1 - x0) / 2, abs(y1 - y0) / 2
        pts = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            pts += [cx + rx * math.cos(a), cy + ry * math.sin(a)]
        return pts

    def center_of(self, shape):
        xs = shape["pts"][0::2]
        ys = shape["pts"][1::2]
        return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

    def rotate_points(self, pts, cx, cy, degrees):
        rad = math.radians(degrees)
        c, s = math.cos(rad), math.sin(rad)
        out = []
        for i in range(0, len(pts), 2):
            dx, dy = pts[i] - cx, pts[i + 1] - cy
            out.append(cx + dx * c - dy * s)
            out.append(cy + dx * s + dy * c)
        return out

    # ---------- canvas items ----------

    def make_item(self, shape):
        kind = shape["kind"]
        if kind in ("line", "pencil"):
            item = self.canvas.create_line(
                *shape["pts"], fill=shape["color"], width=shape["width"],
                capstyle=tk.ROUND, joinstyle=tk.ROUND)
        else:
            item = self.canvas.create_polygon(
                *shape["pts"], outline=shape["color"],
                fill=shape["color"] if shape["fill"] else "",
                width=shape["width"], joinstyle=tk.ROUND)
        shape["item"] = item
        self.item_map[item] = shape
        return item

    def sync_item(self, shape):
        self.canvas.coords(shape["item"], *shape["pts"])
        self.show_selection()

    def show_selection(self):
        self.canvas.delete("sel")
        if self.selected is None:
            return
        x0, y0, x1, y1 = self.canvas.bbox(self.selected["item"])
        self.canvas.create_rectangle(x0 - 4, y0 - 4, x1 + 4, y1 + 4,
                                     outline="#d9480f", dash=(4, 3), tags="sel")

    def select(self, shape):
        self.selected = shape
        self.show_selection()
        if shape is not None:
            self.sync_controls_from(shape)

    def sync_controls_from(self, shape):
        self.fill_on.set(shape["fill"])
        self.line_width.set(shape["width"])

    def shape_at(self, x, y):
        hits = self.canvas.find_overlapping(x - 4, y - 4, x + 4, y + 4)
        for item in reversed(hits):
            if item in self.item_map:
                return self.item_map[item]
        return None

    def apply_style_to_selected(self):
        s = self.selected
        if s is None:
            return
        self.push_undo()
        s["color"] = self.color
        s["width"] = self.line_width.get()
        s["fill"] = self.fill_on.get() and s["kind"] in ("rect", "oval")
        self.canvas.itemconfig(s["item"], width=s["width"])
        if s["kind"] in ("line", "pencil"):
            self.canvas.itemconfig(s["item"], fill=s["color"])
        else:
            self.canvas.itemconfig(s["item"], outline=s["color"],
                                   fill=s["color"] if s["fill"] else "")
        self.show_selection()

    # ---------- undo ----------

    def snapshot(self):
        data = []
        for s in self.shapes:
            d = {k: v for k, v in s.items() if k != "item"}
            data.append(copy.deepcopy(d))
        sel_index = self.shapes.index(self.selected) if self.selected in self.shapes else None
        return data, sel_index

    def push_undo(self):
        self.undo_stack.append(self.snapshot())
        if len(self.undo_stack) > 60:
            self.undo_stack.pop(0)

    def restore(self, snap):
        data, sel_index = snap
        self.canvas.delete("all")
        self.shapes = []
        self.item_map = {}
        for d in data:
            shape = copy.deepcopy(d)
            self.make_item(shape)
            self.shapes.append(shape)
        self.selected = self.shapes[sel_index] if sel_index is not None else None
        self.show_selection()

    def undo(self):
        if not self.undo_stack:
            self.set_status("Nothing to undo.")
            return
        self.restore(self.undo_stack.pop())
        self.set_status("Undone.")

    # ---------- operations ----------

    def copy_selected(self):
        s = self.selected
        if s is None:
            self.set_status("Select a shape first, then copy it.")
            return
        self.push_undo()
        dup = {k: v for k, v in s.items() if k != "item"}
        dup = copy.deepcopy(dup)
        dup["pts"] = [v + COPY_OFFSET for v in dup["pts"]]
        self.make_item(dup)
        self.shapes.append(dup)
        self.select(dup)
        self.set_status("Copied. The new shape is offset a little so you can see it.")

    def delete_selected(self):
        s = self.selected
        if s is None:
            self.set_status("Nothing selected to delete.")
            return
        self.push_undo()
        self.canvas.delete(s["item"])
        del self.item_map[s["item"]]
        self.shapes.remove(s)
        self.select(None)
        self.set_status("Shape deleted. Ctrl+Z brings it back.")

    def rotate_selected(self, degrees):
        s = self.selected
        if s is None:
            self.set_status("Select a shape first, then rotate it.")
            return
        self.push_undo()
        cx, cy = self.center_of(s)
        s["pts"] = self.rotate_points(s["pts"], cx, cy, degrees)
        self.sync_item(s)

    def nudge(self, dx, dy):
        s = self.selected
        if s is None:
            return
        self.push_undo()
        s["pts"] = [v + (dx if i % 2 == 0 else dy) for i, v in enumerate(s["pts"])]
        self.sync_item(s)

    def clear_all(self):
        if not self.shapes:
            return
        self.push_undo()
        self.canvas.delete("all")
        self.shapes = []
        self.item_map = {}
        self.selected = None
        self.set_status("Canvas cleared. Ctrl+Z to get it back.")

    # ---------- mouse handling ----------

    def on_press(self, event):
        self.root.focus_set()
        t = self.tool.get()
        self.start = (event.x, event.y)
        self.last = (event.x, event.y)
        self.undo_saved = False

        if t == "select":
            self.select(self.shape_at(event.x, event.y))
        elif t == "rotate":
            hit = self.shape_at(event.x, event.y)
            if hit is not None:
                self.select(hit)
            if self.selected is not None:
                cx, cy = self.center_of(self.selected)
                self.rotate_last_angle = math.degrees(math.atan2(event.y - cy, event.x - cx))
        elif t == "pencil":
            self.pencil_pts = [event.x, event.y]
            self.select(None)
        else:
            self.select(None)

    def on_drag(self, event):
        t = self.tool.get()
        if self.start is None:
            return

        if t == "select" and self.selected is not None:
            dx, dy = event.x - self.last[0], event.y - self.last[1]
            if not self.undo_saved:
                self.push_undo()
                self.undo_saved = True
            s = self.selected
            s["pts"] = [v + (dx if i % 2 == 0 else dy) for i, v in enumerate(s["pts"])]
            self.sync_item(s)

        elif t == "rotate" and self.selected is not None:
            s = self.selected
            cx, cy = self.center_of(s)
            angle = math.degrees(math.atan2(event.y - cy, event.x - cx))
            delta = angle - self.rotate_last_angle
            if not self.undo_saved:
                self.push_undo()
                self.undo_saved = True
            s["pts"] = self.rotate_points(s["pts"], cx, cy, delta)
            self.rotate_last_angle = angle
            self.sync_item(s)

        elif t == "pencil":
            self.pencil_pts += [event.x, event.y]
            if len(self.pencil_pts) >= 4:
                if self.temp_item is None:
                    self.temp_item = self.canvas.create_line(
                        *self.pencil_pts, fill=self.color, width=self.line_width.get(),
                        capstyle=tk.ROUND, joinstyle=tk.ROUND)
                else:
                    self.canvas.coords(self.temp_item, *self.pencil_pts)

        elif t in ("line", "rect", "oval"):
            if self.temp_item is not None:
                self.canvas.delete(self.temp_item)
            pts = self.build_points(t, self.start[0], self.start[1], event.x, event.y)
            if t == "line":
                self.temp_item = self.canvas.create_line(
                    *pts, fill=self.color, width=self.line_width.get(), capstyle=tk.ROUND)
            else:
                self.temp_item = self.canvas.create_polygon(
                    *pts, outline=self.color,
                    fill=self.color if self.fill_on.get() else "",
                    width=self.line_width.get())

        self.last = (event.x, event.y)

    def on_release(self, event):
        t = self.tool.get()
        if self.start is None:
            return

        if self.temp_item is not None:
            self.canvas.delete(self.temp_item)
            self.temp_item = None

        if t in ("line", "rect", "oval"):
            moved = math.hypot(event.x - self.start[0], event.y - self.start[1])
            if moved >= 3:
                self.add_shape(t, self.build_points(t, self.start[0], self.start[1], event.x, event.y))
        elif t == "pencil" and len(self.pencil_pts) >= 4:
            self.add_shape("pencil", list(self.pencil_pts))

        self.pencil_pts = []
        self.start = None
        self.last = None

    def add_shape(self, kind, pts):
        self.push_undo()
        shape = {
            "kind": kind,
            "pts": pts,
            "color": self.color,
            "width": self.line_width.get(),
            "fill": self.fill_on.get() and kind in ("rect", "oval"),
        }
        self.make_item(shape)
        self.shapes.append(shape)
        self.set_status("Added a %s. Switch to Select / Move to work with it." % kind)


def main():
    root = tk.Tk()
    DrawingApp(root)
    root.resizable(False, False)
    root.mainloop()


if __name__ == "__main__":
    main()
