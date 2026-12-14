import shutil
import sys
from pathlib import Path

from thebutton.folders import get_user_folders

EXTENSIONS = {
    "pictures": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg"],
    "documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
                  ".odt", ".ods", ".odp", ".txt", ".csv", ".rtf"],
    "videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm"],
    "music": [".mp3", ".wav", ".flac", ".m4a", ".ogg", ".wma"],
}


def find_folder(file):
    extension = file.suffix.lower()
    for folder, extensions in EXTENSIONS.items():
        if extension in extensions:
            return folder
    return None


def free_name(target, taken):
    # if the folder already has a file with that name, use "name (1).ext",
    # "name (2).ext"... like the explorer does
    candidate = target
    number = 1
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem} ({number}){target.suffix}")
        number += 1
    return candidate


def plan_moves(source, folders):
    moves = []
    for file in sorted(source.iterdir()):
        if not file.is_file():
            continue
        folder = find_folder(file)
        if folder is not None:
            target = free_name(folders[folder] / file.name, {t for _, t in moves})
            moves.append((file, target))
    return moves


def move_files(moves):
    for file, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, target)


if __name__ == "__main__":
    # without --move it only says what it would do
    args = [arg for arg in sys.argv[1:] if arg != "--move"]
    source = Path(args[0]) if args else get_user_folders()["desktop"]
    moves = plan_moves(source, get_user_folders())
    for file, target in moves:
        print(f"{file.name} -> {target}")
    if "--move" in sys.argv:
        move_files(moves)
        print(f"{len(moves)} files moved")
