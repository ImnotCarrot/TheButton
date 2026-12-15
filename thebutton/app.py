import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from thebutton import history
from thebutton.folders import get_user_folders
from thebutton.organizer import plan_moves


class App:
    def __init__(self, root, sources, folders, log):
        self.root = root
        self.sources = sources
        self.folders = folders
        self.log = log

        root.title("TheButton")
        root.geometry("460x380")

        self.choice = tk.StringVar(value=next(iter(sources)))
        menu = tk.OptionMenu(root, self.choice, *sources, command=lambda _: self.refresh())
        menu.pack(fill="x", padx=10, pady=(10, 0))

        self.label = tk.Label(root, anchor="w")
        self.label.pack(fill="x", padx=10, pady=(10, 0))

        self.listbox = tk.Listbox(root)
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.button = tk.Button(root, text="Ordenar", height=2, command=self.sort)
        self.button.pack(fill="x", padx=10, pady=(0, 5))

        self.undo_button = tk.Button(root, text="Deshacer", command=self.undo)
        self.undo_button.pack(fill="x", padx=10, pady=(0, 10))

        self.refresh()

    @property
    def source(self):
        return self.sources[self.choice.get()]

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
        if self.moves:
            files = "archivo" if len(self.moves) == 1 else "archivos"
            self.label.config(text=f"{len(self.moves)} {files} para ordenar")
            self.button.config(state=tk.NORMAL)
        else:
            self.label.config(text=empty_text)
            self.button.config(state=tk.DISABLED)
        has_history = bool(history.load(self.log))
        self.undo_button.config(state=tk.NORMAL if has_history else tk.DISABLED)

    def sort(self):
        failed = history.move_and_remember(self.moves, self.log)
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
        messagebox.showerror("TheButton", "\n".join([title, "", *lines]))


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
