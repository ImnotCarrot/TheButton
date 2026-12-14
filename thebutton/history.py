import json
import os
import shutil
from pathlib import Path

from thebutton.organizer import free_name, move_files


def log_path():
    return Path(os.environ["LOCALAPPDATA"]) / "TheButton" / "last_moves.json"


def save(moves, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([[str(file), str(target)] for file, target in moves]))


def load(path):
    if not path.exists():
        return []
    return [(Path(file), Path(target)) for file, target in json.loads(path.read_text())]


def move_and_remember(moves, path):
    # one by one, so if a file fails the ones already moved can still be undone
    done = []
    try:
        for move in moves:
            move_files([move])
            done.append(move)
    finally:
        if done:
            save(done, path)


def undo(path):
    moves = load(path)
    try:
        while moves:
            original, moved = moves[-1]
            if moved.exists():
                shutil.move(moved, free_name(original, set()))
            moves.pop()
    finally:
        # whatever couldn't go back stays in the log for the next try
        if moves:
            save(moves, path)
        else:
            path.unlink(missing_ok=True)
