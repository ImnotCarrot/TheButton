import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from tidybutton import history
from tidybutton.folders import get_user_folders
from tidybutton.organizer import plan_moves


class App:
    def __init__(self, root, sources, folders, log):
        self.root = root
        self.sources = sources
        self.folders = folders
        self.log = log
        self.skipped = set()

        root.title("TidyButton")
        root.geometry("460x380")

        self.choice = tk.StringVar(value=next(iter(sources)))
        top = tk.Frame(root)
        top.pack(fill="x", padx=10, pady=(10, 0))
        # the buttons go first so a long name can't push them out of the window
        tk.Button(top, text="Actualizar", command=self.refresh).pack(side="right")
        tk.Button(top, text="Elegir carpeta…", command=self.choose_folder).pack(side="right", padx=5)
        self.menu = tk.OptionMenu(top, self.choice, *sources, command=lambda _: self.refresh())
        self.menu.pack(side="left", fill="x", expand=True)

        self.label = tk.Label(root, anchor="w")
        self.label.pack(fill="x", padx=10, pady=(10, 0))

        self.listbox = tk.Listbox(root, selectmode="multiple", exportselection=False, activestyle="none")
        self.listbox.bind("<Button-1>", self.ignore_empty_space)
        self.listbox.bind("<<ListboxSelect>>", lambda _: self.update_selection())
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.button = tk.Button(root, text="Ordenar", height=2, command=self.sort)
        self.button.pack(fill="x", padx=10, pady=(0, 5))

        self.undo_button = tk.Button(root, text="Deshacer", command=self.undo)
        self.undo_button.pack(fill="x", padx=10, pady=(0, 10))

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
        name = path.name
        # a drive has no name, and two folders can share one
        if not name or name in self.sources:
            name = str(path)
        self.sources[name] = path
        self.menu["menu"].add_command(label=name, command=lambda: self.select(name))
        self.select(name)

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
        self.listbox.delete(0, tk.END)
        for file, target in self.moves:
            self.listbox.insert(tk.END, f"{file.name}  ->  {target.parent.name}")
            if file not in self.skipped:
                self.listbox.selection_set(tk.END)
        if self.moves:
            self.update_selection()
        else:
            self.label.config(text=empty_text)
            self.button.config(state=tk.DISABLED)
        has_history = bool(history.load(self.log))
        self.undo_button.config(state=tk.NORMAL if has_history else tk.DISABLED)

    def ignore_empty_space(self, event):
        # a click below the list would change the last file
        box = self.listbox.bbox(tk.END)
        if box and event.y > box[1] + box[3]:
            return "break"

    def update_selection(self):
        selected = self.listbox.curselection()
        for index, (file, _) in enumerate(self.moves):
            if index in selected:
                self.skipped.discard(file)
            else:
                self.skipped.add(file)
        total = len(self.moves)
        count = total if len(selected) == total else f"{len(selected)} de {total}"
        files = "archivo" if total == 1 else "archivos"
        self.label.config(text=f"{count} {files} para ordenar")
        self.button.config(state=tk.NORMAL if selected else tk.DISABLED)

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
        path = Path(sys.argv[1])
        sources = {str(path): path, **sources}
    root = tk.Tk()
    App(root, sources, folders, history.log_path())
    root.mainloop()


if __name__ == "__main__":
    main()
