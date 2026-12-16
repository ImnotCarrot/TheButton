import json
import tempfile
import unittest
from pathlib import Path

from tidybutton import history
from tidybutton.organizer import plan_moves


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.source = base / "desktop"
        self.source.mkdir()
        self.folders = {name: base / name for name in ["pictures", "documents", "videos", "music"]}
        self.log = base / "log" / "last_moves.json"

    def tearDown(self):
        self.tmp.cleanup()

    def names(self, folder):
        return sorted(p.name for p in folder.iterdir())

    def test_undo_puts_files_back(self):
        for name in ["photo.jpg", "cv.pdf"]:
            (self.source / name).write_text(name)
        history.move_and_remember(plan_moves(self.source, self.folders), self.log)
        self.assertEqual(self.names(self.source), [])

        history.undo(self.log)
        self.assertEqual(self.names(self.source), ["cv.pdf", "photo.jpg"])
        self.assertEqual(self.names(self.folders["pictures"]), [])
        self.assertFalse(self.log.exists())

    def test_undo_does_not_overwrite(self):
        (self.source / "photo.jpg").write_text("old")
        history.move_and_remember(plan_moves(self.source, self.folders), self.log)
        (self.source / "photo.jpg").write_text("new")

        history.undo(self.log)
        self.assertEqual(self.names(self.source), ["photo (1).jpg", "photo.jpg"])
        self.assertEqual((self.source / "photo.jpg").read_text(), "new")

    def test_open_file_does_not_stop_the_rest(self):
        for name in ["a.jpg", "b.jpg", "c.jpg"]:
            (self.source / name).write_text(name)
        with open(self.source / "b.jpg"):
            failed = history.move_and_remember(plan_moves(self.source, self.folders), self.log)
        self.assertEqual([file.name for file, _ in failed], ["b.jpg"])
        self.assertEqual(self.names(self.source), ["b.jpg"])
        self.assertEqual(self.names(self.folders["pictures"]), ["a.jpg", "c.jpg"])

    def test_undo_keeps_open_file_for_later(self):
        for name in ["a.jpg", "b.jpg", "c.jpg"]:
            (self.source / name).write_text(name)
        history.move_and_remember(plan_moves(self.source, self.folders), self.log)
        with open(self.folders["pictures"] / "b.jpg"):
            failed = history.undo(self.log)
        self.assertEqual([file.name for file, _ in failed], ["b.jpg"])
        self.assertEqual(self.names(self.source), ["a.jpg", "c.jpg"])

        self.assertEqual(history.undo(self.log), [])
        self.assertEqual(self.names(self.source), ["a.jpg", "b.jpg", "c.jpg"])

    def test_name_taken_after_the_plan(self):
        (self.source / "photo.jpg").write_text("mine")
        moves = plan_moves(self.source, self.folders)
        self.folders["pictures"].mkdir()
        (self.folders["pictures"] / "photo.jpg").write_text("other")

        history.move_and_remember(moves, self.log)
        self.assertEqual((self.folders["pictures"] / "photo.jpg").read_text(), "other")
        self.assertEqual((self.folders["pictures"] / "photo (1).jpg").read_text(), "mine")

        history.undo(self.log)
        self.assertEqual((self.source / "photo.jpg").read_text(), "mine")
        self.assertEqual(self.names(self.folders["pictures"]), ["photo.jpg"])

    def test_undo_several_sorts(self):
        for name in ["first.jpg", "second.jpg"]:
            (self.source / name).write_text(name)
            history.move_and_remember(plan_moves(self.source, self.folders), self.log)

        history.undo(self.log)
        self.assertEqual(self.names(self.source), ["second.jpg"])
        history.undo(self.log)
        self.assertEqual(self.names(self.source), ["first.jpg", "second.jpg"])
        self.assertFalse(self.log.exists())

    def test_log_from_older_version(self):
        self.folders["pictures"].mkdir()
        moved = self.folders["pictures"] / "photo.jpg"
        moved.write_text("photo")
        self.log.parent.mkdir()
        self.log.write_text(json.dumps([[str(self.source / "photo.jpg"), str(moved)]]))

        history.undo(self.log)
        self.assertEqual(self.names(self.source), ["photo.jpg"])

    def test_damaged_log(self):
        self.log.parent.mkdir()
        for text in ["", "{bro", "[1]", "[[]]", "null"]:
            self.log.write_text(text)
            self.assertEqual(history.load(self.log), [])

    def test_nothing_to_undo(self):
        self.assertEqual(history.load(self.log), [])
        history.undo(self.log)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
