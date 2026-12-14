import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from thebutton import history
from thebutton.folders import get_user_folders
from thebutton.organizer import plan_moves


class App:
    def __init__(self, root, source, folders, log):
        self.root = root
        self.source = source
        self.folders = folders
        self.log = log

        root.title("TheButton")
        root.geometry("460x360")

        self.label = tk.Label(root, anchor="w")
        self.label.pack(fill="x", padx=10, pady=(10, 0))

        self.listbox = tk.Listbox(root)
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.button = tk.Button(root, text="Ordenar", height=2, command=self.sort)
        self.button.pack(fill="x", padx=10, pady=(0, 5))

        self.undo_button = tk.Button(root, text="Deshacer", command=self.undo)
        self.undo_button.pack(fill="x", padx=10, pady=(0, 10))

        self.refresh()

    def refresh(self):
        self.moves = plan_moves(self.source, self.folders)
        self.listbox.delete(0, tk.END)
        for file, target in self.moves:
            self.listbox.insert(tk.END, f"{file.name}  ->  {target.parent.name}")
        if self.moves:
            self.label.config(text=f"{len(self.moves)} archivos para ordenar en {self.source}")
            self.button.config(state=tk.NORMAL)
        else:
            self.label.config(text=f"No hay nada que ordenar en {self.source}")
            self.button.config(state=tk.DISABLED)
        has_history = bool(history.load(self.log))
        self.undo_button.config(state=tk.NORMAL if has_history else tk.DISABLED)

    def sort(self):
        try:
            history.move_and_remember(self.moves, self.log)
        except OSError as error:
            # usually a file that is open in another program
            messagebox.showerror("TheButton", f"No se ha podido mover algún archivo:\n{error}")
        self.refresh()

    def undo(self):
        try:
            history.undo(self.log)
        except OSError as error:
            messagebox.showerror("TheButton", f"No se ha podido devolver algún archivo:\n{error}")
        self.refresh()


def main():
    folders = get_user_folders()
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else folders["desktop"]
    root = tk.Tk()
    App(root, source, folders, history.log_path())
    root.mainloop()


if __name__ == "__main__":
    main()
