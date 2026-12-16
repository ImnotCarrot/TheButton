import os
import shutil
import sys
from pathlib import Path

from tidybutton.folders import get_user_folders

OTHER_DRIVE = 17  # windows error when renaming from one drive to another

EXTENSIONS = {
    "pictures": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".svg",
                 ".tif", ".tiff", ".avif"],
    "documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
                  ".odt", ".ods", ".odp", ".txt", ".csv", ".rtf",
                  ".md", ".epub", ".mobi", ".zip", ".rar", ".7z"],
    "videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".webm", ".m4v", ".mpg", ".mpeg"],
    "music": [".mp3", ".wav", ".flac", ".m4a", ".ogg", ".wma", ".aac", ".opus"],
}


def find_folder(file):
    extension = file.suffix.lower()
    for folder, extensions in EXTENSIONS.items():
        if extension in extensions:
            return folder
    return None


def free_name(target, taken):
    # same numbering as the explorer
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
        # already in its place, moving it would only rename it
        if folder is None or folders[folder].resolve() == source.resolve():
            continue
        target = free_name(folders[folder] / file.name, {t for _, t in moves})
        moves.append((file, target))
    return moves


def move_file(file, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    # the name could have been taken since the list was made
    target = free_name(target, set())
    try:
        # not shutil.move, it overwrites and leaves a copy if the file is open
        os.rename(file, target)
    except OSError as error:
        if error.winerror != OTHER_DRIVE:
            raise
        try:
            shutil.copy2(file, target)
            file.unlink()
        except OSError:
            target.unlink(missing_ok=True)
            raise
    return target


def move_files(moves):
    for file, target in moves:
        move_file(file, target)


if __name__ == "__main__":
    args = [arg for arg in sys.argv[1:] if arg != "--move"]
    source = Path(args[0]) if args else get_user_folders()["desktop"]
    moves = plan_moves(source, get_user_folders())
    for file, target in moves:
        print(f"{file.name} -> {target}")
    if "--move" in sys.argv:
        move_files(moves)
        print(f"{len(moves)} files moved")
