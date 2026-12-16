import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from tidybutton import history, theme
from tidybutton.folders import get_user_folders
from tidybutton.organizer import plan_moves

ICON = Path(__file__).parent / "icon.ico"


def name_for(path, sources):
    # a drive has no name, and two folders can share one
    if not path.name or path.name in sources:
        return str(path)
    return path.name


class App:
    def __init__(self, root, sources, folders, log):
        self.root = root
        self.sources = sources
        self.folders = folders
        self.log = log
        self.skipped = set()
        self.checks = theme.apply(root)

        root.title("TidyButton")
        root.iconbitmap(default=ICON)
        root.geometry("560x600")
        root.minsize(460, 360)

        self.choice = tk.StringVar(value=next(iter(sources)))
        self.sidebar = ttk.Frame(root, style="Sidebar.TFrame", width=164, padding=(12, 18))
        # so a long name doesn't make it wider
        self.sidebar.pack_propagate(False)
        self.sidebar.pack(side="left", fill="y")
        # the buttons go first so many folders can't push them out of the window
        self.undo_button = ttk.Button(self.sidebar, text="Deshacer", style="Sidebar.TButton", command=self.undo)
        self.undo_button.pack(side="bottom", fill="x")
        ttk.Button(self.sidebar, text="Elegir carpeta…", style="Sidebar.TButton",
                   command=self.choose_folder).pack(side="bottom", fill="x", pady=(0, 8))
        ttk.Label(self.sidebar, text="Carpetas", style="Sidebar.TLabel").pack(fill="x", padx=10, pady=(4, 10))
        for name in sources:
            self.add_to_sidebar(name)

        main = ttk.Frame(root, padding=(18, 18))
        main.pack(side="left", fill="both", expand=True)
        top = ttk.Frame(main)
        top.pack(fill="x")
        ttk.Button(top, text="Actualizar", style="Plain.TButton", command=self.refresh).pack(side="right", padx=(8, 0))
        ttk.Label(top, textvariable=self.choice, style="Title.TLabel").pack(side="left")
        self.path = ttk.Label(main, style="Muted.TLabel")
        self.path.pack(fill="x", pady=(2, 14))

        # packed before the list so a small window doesn't hide it
        self.button = ttk.Button(main, style="Accent.TButton", command=self.sort)
        self.button.pack(side="bottom", fill="x", pady=(14, 0))

        border = tk.Frame(main, background=theme.BORDER)
        border.pack(fill="both", expand=True)
        card = ttk.Frame(border, style="Card.TFrame", padding=(12, 8, 4, 8))
        card.pack(fill="both", expand=True, padx=1, pady=1)
        self.scrollbar = ttk.Scrollbar(card)
        self.scrollbar.pack(side="right", fill="y")
        self.tree = ttk.Treeview(card, show="tree", selectmode="browse", yscrollcommand=self.scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.tree.yview)
        self.tree.tag_configure("group", font=theme.BOLD, foreground=theme.LILAC)
        self.tree.tag_configure("skipped", foreground=theme.MUTED)
        self.tree.bind("<Button-1>", self.click)
        self.tree.bind("<Double-1>", self.click)
        self.tree.bind("<space>", self.press_space)
        self.empty = ttk.Label(card, style="Empty.TLabel")

        self.refresh()

    @property
    def source(self):
        return self.sources[self.choice.get()]

    def choose_folder(self):
        chosen = filedialog.askdirectory(title="Elegir carpeta")
        if chosen:
            self.add_source(Path(chosen))

    def add_source(self, path):
        for name, source in self.sources.items():
            if source == path:
                self.select(name)
                return
        name = name_for(path, self.sources)
        self.sources[name] = path
        self.add_to_sidebar(name)
        self.select(name)

    def add_to_sidebar(self, name):
        ttk.Radiobutton(self.sidebar, text=name, value=name, variable=self.choice, style="Folder.TRadiobutton",
                        cursor="hand2", command=self.refresh).pack(fill="x", pady=(0, 4))

    def select(self, name):
        self.choice.set(name)
        self.refresh()

    def refresh(self):
        empty_text = "No hay nada que ordenar"
        try:
            self.moves = plan_moves(self.source, self.folders)
        except OSError:
            self.moves = []
            empty_text = "No se puede abrir la carpeta"
        self.path.config(text=self.source)
        self.tree.delete(*self.tree.get_children())
        self.files = {}
        groups = {}
        for file, target in self.moves:
            if target.parent not in groups:
                groups[target.parent] = self.tree.insert("", tk.END, open=True)
            item = self.tree.insert(groups[target.parent], tk.END, text=f"  {file.name}")
            self.files[item] = file
        self.groups = {item: folder.name for folder, item in groups.items()}
        if self.moves:
            self.empty.place_forget()
        else:
            self.empty.config(text=empty_text)
            self.empty.place(relx=0.5, rely=0.5, anchor="center")
        self.update_checks()
        has_history = bool(history.load(self.log))
        self.undo_button.config(state=tk.NORMAL if has_history else tk.DISABLED)

    def click(self, event):
        item = self.tree.identify_row(event.y)
        self.tree.focus_set()
        self.tree.selection_set()
        if item:
            self.tree.focus(item)
            self.toggle(item)
        # so a double click doesn't close the group
        return "break"

    def press_space(self, event):
        if self.tree.focus():
            self.toggle(self.tree.focus())
        return "break"

    def toggle(self, item):
        files = {self.files[child] for child in self.tree.get_children(item) or [item]}
        if files & self.skipped:
            self.skipped -= files
        else:
            self.skipped |= files
        self.update_checks()

    def update_checks(self):
        for item, file in self.files.items():
            skipped = file in self.skipped
            self.tree.item(item, image=self.checks["none" if skipped else "all"],
                           tags=["skipped"] if skipped else [])
        for group, name in self.groups.items():
            files = [self.files[item] for item in self.tree.get_children(group)]
            chosen = sum(file not in self.skipped for file in files)
            check = "all" if chosen == len(files) else "some" if chosen else "none"
            count = len(files) if chosen == len(files) else f"{chosen} de {len(files)}"
            self.tree.item(group, text=f"  {name}  ·  {count}", image=self.checks[check], tags=["group"])
        total = sum(file not in self.skipped for file in self.files.values())
        files = "archivo" if total == 1 else "archivos"
        self.button.config(text=f"Ordenar {total} {files}" if total else "Ordenar",
                           state=tk.NORMAL if total else tk.DISABLED)

    def sort(self):
        moves = [(file, target) for file, target in self.moves if file not in self.skipped]
        failed = history.move_and_remember(moves, self.log)
        self.refresh()
        self.show_failed("No se ha podido mover:", failed)

    def undo(self):
        failed = history.undo(self.log)
        self.refresh()
        self.show_failed("No se ha podido devolver:", failed)

    def show_failed(self, title, failed):
        if not failed:
            return
        lines = [f"{file.name}: {error.strerror}" for file, error in failed[:10]]
        if len(failed) > 10:
            lines.append(f"... y {len(failed) - 10} más")
        messagebox.showerror("TidyButton", "\n".join([title, "", *lines]))


def main():
    folders = get_user_folders()
    sources = {"Escritorio": folders["desktop"], "Descargas": folders["downloads"]}
    if len(sys.argv) > 1:
        path = Path(sys.argv[1]).resolve()
        # so the desktop or downloads don't show up twice
        sources = {name: source for name, source in sources.items() if source != path}
        sources = {name_for(path, sources): path, **sources}
    root = tk.Tk()
    App(root, sources, folders, history.log_path())
    root.mainloop()


if __name__ == "__main__":
    main()
