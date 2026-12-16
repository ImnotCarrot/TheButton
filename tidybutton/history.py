import json
import os
from pathlib import Path

from tidybutton.organizer import move_file

MAX_SORTS = 20


def log_path():
    return Path(os.environ["LOCALAPPDATA"]) / "TidyButton" / "last_moves.json"


def save(sorts, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [[[str(file), str(target)] for file, target in moves] for moves in sorts[-MAX_SORTS:]]
    path.write_text(json.dumps(data))


def load(path):
    if not path.exists():
        return []
    try:
        sorts = json.loads(path.read_text())
        if sorts and isinstance(sorts[0][0], str):
            # older versions only saved the last sort
            sorts = [sorts]
        return [[(Path(file), Path(target)) for file, target in moves] for moves in sorts]
    except (ValueError, TypeError, LookupError):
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
            save([*load(path), done], path)
    return failed


def undo(path):
    sorts = load(path)
    moves = sorts.pop() if sorts else []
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
        sorts.append(moves)
    if sorts:
        save(sorts, path)
    else:
        path.unlink(missing_ok=True)
    return failed
