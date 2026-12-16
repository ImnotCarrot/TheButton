import math
import tkinter as tk
from tkinter import ttk

BACKGROUND = "#fff7fa"
SIDEBAR = "#fbe1eb"
SURFACE = "#ffffff"
BORDER = "#f0cbda"
TEXT = "#3d2030"
MUTED = "#80586b"
DISABLED = "#b08d9c"
HOVER = "#fdeef4"
LILAC = "#7b4a9e"
ACCENT = "#c23a78"
ACCENT_HOVER = "#a93068"
ACCENT_PRESSED = "#8b2454"

FONT = ("Segoe UI", 10)
BOLD = ("Segoe UI Semibold", 10)
TITLE = ("Segoe UI Semibold", 16)

TICK = [((4.5, 9.5), (7.5, 12.5)), ((7.5, 12.5), (13.5, 6))]
DASH = [((5, 9), (13, 9))]


def mix(back, front, amount):
    amount = min(max(amount, 0), 1)
    pairs = zip(bytes.fromhex(back[1:]), bytes.fromhex(front[1:]))
    return "#" + "".join(f"{round(b + (f - b) * amount):02x}" for b, f in pairs)


def distance(x, y, line):
    (x1, y1), (x2, y2) = line
    dx, dy = x2 - x1, y2 - y1
    along = ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)
    along = min(max(along, 0), 1)
    return math.hypot(x - x1 - along * dx, y - y1 - along * dy)


# tkinter has no rounded corners, so the boxes are drawn pixel by pixel
def draw_box(size, radius, fill, border, back, lines=(), stretch=(0, 0)):
    rows = []
    for row in range(size):
        colors = []
        for column in range(size):
            x, y = column + 0.5, row + 0.5
            dx = abs(x - size / 2) - size / 2 + radius
            dy = abs(y - size / 2) - size / 2 + radius
            edge = math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - radius
            color = mix(back, border, 0.5 - edge)
            color = mix(color, fill, -0.5 - edge)
            for line in lines:
                color = mix(color, SURFACE, 1.4 - distance(x, y, line))
            colors.append(color)
        colors[size // 2:size // 2] = [colors[size // 2]] * stretch[0]
        rows.append("{" + " ".join(colors) + "}")
    rows[size // 2:size // 2] = [rows[size // 2]] * stretch[1]
    image = tk.PhotoImage(width=size + stretch[0], height=size + stretch[1])
    image.put(" ".join(rows))
    return image


# windows repeats the middle of the image to fill the button, and with a small
# one it takes so long that the window flickers when it's maximized
def draw_button(fill, border, back):
    return draw_box(20, 8, fill, border, back, stretch=(400, 40))


def button_style(style, name, back, normal, hover, pressed, disabled, focus):
    boxes = [draw_button(fill, border, back)
             for fill, border in (normal, disabled, pressed, focus, hover)]
    style.element_create(
        f"{name}.box", "image", boxes[0],
        ("disabled", boxes[1]), ("pressed", boxes[2]), ("focus", boxes[3]), ("active", boxes[4]),
        border=9, padding=0, width=20, height=20, sticky="nsew",
    )
    style.layout(name, [(f"{name}.box", {"sticky": "nsew", "children": [
        ("Button.padding", {"sticky": "nsew", "children": [("Button.label", {"sticky": ""})]}),
    ]})])
    return boxes


def apply(root):
    root.configure(background=BACKGROUND)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=BACKGROUND, foreground=TEXT, font=FONT)
    style.configure("Title.TLabel", font=TITLE, foreground=LILAC)
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Empty.TLabel", background=SURFACE, foreground=MUTED)
    style.configure("Card.TFrame", background=SURFACE)
    style.configure("Sidebar.TFrame", background=SIDEBAR)
    style.configure("Sidebar.TLabel", background=SIDEBAR, foreground=LILAC, font=BOLD)

    images = []
    for name, back in (("Plain.TButton", BACKGROUND), ("Sidebar.TButton", SIDEBAR)):
        images += button_style(
            style, name, back,
            normal=(SURFACE, BORDER), hover=(HOVER, ACCENT), pressed=(BORDER, ACCENT),
            disabled=(back, BORDER), focus=(SURFACE, ACCENT),
        )
        style.configure(name, padding=(14, 9))
        style.map(name, foreground=[("disabled", DISABLED)])

    images += button_style(
        style, "Accent.TButton", BACKGROUND,
        normal=(ACCENT, ACCENT), hover=(ACCENT_HOVER, ACCENT_HOVER), pressed=(ACCENT_PRESSED, ACCENT_PRESSED),
        disabled=(BORDER, BORDER), focus=(ACCENT, TEXT),
    )
    style.configure("Accent.TButton", padding=(14, 13), font=BOLD, foreground=SURFACE)
    style.map("Accent.TButton", foreground=[("disabled", MUTED)])

    folder = [draw_button(fill, border, SIDEBAR)
              for fill, border in ((SIDEBAR, SIDEBAR), (SURFACE, SURFACE), (SIDEBAR, ACCENT), (BORDER, BORDER))]
    style.element_create(
        "Folder.box", "image", folder[0],
        ("selected", folder[1]), ("focus", folder[2]), ("active", folder[3]),
        border=9, padding=0, width=20, height=20, sticky="nsew",
    )
    style.layout("Folder.TRadiobutton", [("Folder.box", {"sticky": "nsew", "children": [
        ("Radiobutton.padding", {"sticky": "nsew", "children": [("Radiobutton.label", {"sticky": "w"})]}),
    ]})])
    style.configure("Folder.TRadiobutton", padding=(12, 9))
    style.map("Folder.TRadiobutton", foreground=[("selected", ACCENT)], font=[("selected", BOLD)], background=[])
    images += folder

    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nsew"})])
    style.layout("Treeview.Item", [("Treeitem.padding", {"sticky": "nsew", "children": [
        ("Treeitem.image", {"side": "left", "sticky": ""}),
        ("Treeitem.text", {"side": "left", "sticky": ""}),
    ]})])
    style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, rowheight=30, indent=24)
    style.map("Treeview", background=[("selected", HOVER)], foreground=[])

    style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("Vertical.Scrollbar.thumb", {"expand": True, "sticky": "nsew"}),
    ]})])
    style.configure("Vertical.TScrollbar", background=BORDER, troughcolor=SURFACE, bordercolor=SURFACE,
                    lightcolor=BORDER, darkcolor=BORDER, arrowsize=10, gripcount=0)
    # disabled means that everything fits, so it is hidden
    hidden = [("disabled", SURFACE)]
    style.map("Vertical.TScrollbar", background=[*hidden, ("active", MUTED)], lightcolor=hidden, darkcolor=hidden)

    checks = {
        "all": draw_box(18, 5, ACCENT, ACCENT, SURFACE, TICK),
        "some": draw_box(18, 5, ACCENT, ACCENT, SURFACE, DASH),
        "none": draw_box(18, 5, SURFACE, "#c99bb0", SURFACE),
    }
    # tkinter doesn't keep the images alive by itself
    root.theme_images = images
    return checks
