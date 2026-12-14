import tempfile
import unittest
from pathlib import Path

from thebutton import history
from thebutton.organizer import plan_moves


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

    def test_nothing_to_undo(self):
        self.assertEqual(history.load(self.log), [])
        history.undo(self.log)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
