import json
import os
from pathlib import Path

from thebutton.organizer import move_file


def log_path():
    return Path(os.environ["LOCALAPPDATA"]) / "TheButton" / "last_moves.json"


def save(moves, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([[str(file), str(target)] for file, target in moves]))


def load(path):
    if not path.exists():
        return []
    try:
        return [(Path(file), Path(target)) for file, target in json.loads(path.read_text())]
    except (ValueError, TypeError):
        # so a damaged log doesn't stop the app from opening
        return []


def move_and_remember(moves, path):
    done = []
    failed = []
    try:
        for file, target in moves:
            try:
                done.append((file, move_file(file, target)))
            except OSError as error:
                failed.append((file, error))
    finally:
        if done:
            save(done, path)
    return failed


def undo(path):
    moves = load(path)
    failed = []
    for original, moved in reversed(moves.copy()):
        try:
            if moved.exists():
                move_file(moved, original)
            moves.remove((original, moved))
        except OSError as error:
            failed.append((moved, error))
    # whatever couldn't go back stays in the log for the next try
    if moves:
        save(moves, path)
    else:
        path.unlink(missing_ok=True)
    return failed
