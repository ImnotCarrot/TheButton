import shutil
import sys
from pathlib import Path

from thebutton.folders import get_user_folders

EXTENSIONS = {
    "pictures": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg"],
    "documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
                  ".odt", ".ods", ".odp", ".txt", ".csv", ".rtf"],
    "videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm"],
}


def find_folder(file):
    extension = file.suffix.lower()
    for folder, extensions in EXTENSIONS.items():
        if extension in extensions:
            return folder
    return None


def plan_moves(source, folders):
    moves = []
    for file in sorted(source.iterdir()):
        if not file.is_file():
            continue
        folder = find_folder(file)
        if folder is not None:
            moves.append((file, folders[folder] / file.name))
    return moves


def move_files(moves):
    for file, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, target)


if __name__ == "__main__":
    # for now it only says what it would do, and the folder is passed by hand
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else get_user_folders()["desktop"]
    for file, target in plan_moves(source, get_user_folders()):
        print(f"{file.name} -> {target.parent}")
