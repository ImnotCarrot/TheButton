import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tidybutton.organizer import OTHER_DRIVE, find_folder, free_name, move_file, move_files, plan_moves


class OrganizerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.source = base / "desktop"
        self.source.mkdir()
        self.folders = {name: base / name for name in ["pictures", "documents", "videos", "music"]}

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(path.name)
        return path

    def test_find_folder(self):
        self.assertEqual(find_folder(Path("photo.JPG")), "pictures")
        self.assertEqual(find_folder(Path("cv.pdf")), "documents")
        self.assertEqual(find_folder(Path("backup.zip")), "documents")
        self.assertEqual(find_folder(Path("song.mp3")), "music")
        self.assertIsNone(find_folder(Path("setup.exe")))
        self.assertIsNone(find_folder(Path("no_extension")))

    def test_free_name_when_taken(self):
        target = self.make(self.folders["pictures"] / "photo.jpg")
        self.make(self.folders["pictures"] / "photo (1).jpg")
        self.assertEqual(free_name(target, set()).name, "photo (2).jpg")

    def test_plan_skips_folders_and_unknown_files(self):
        self.make(self.source / "photo.jpg")
        self.make(self.source / "setup.exe")
        (self.source / "folder.mp4").mkdir()
        moves = plan_moves(self.source, self.folders)
        self.assertEqual([file.name for file, _ in moves], ["photo.jpg"])

    def test_plan_skips_files_already_in_place(self):
        self.make(self.folders["pictures"] / "photo.jpg")
        self.make(self.folders["pictures"] / "cv.pdf")
        moves = plan_moves(self.folders["pictures"], self.folders)
        self.assertEqual([file.name for file, _ in moves], ["cv.pdf"])

    def test_move_files(self):
        self.make(self.source / "cv.pdf")
        self.make(self.folders["documents"] / "cv.pdf")
        move_files(plan_moves(self.source, self.folders))
        self.assertEqual(list(self.source.iterdir()), [])
        names = sorted(p.name for p in self.folders["documents"].iterdir())
        self.assertEqual(names, ["cv (1).pdf", "cv.pdf"])

    def test_move_to_another_drive(self):
        file = self.make(self.source / "cv.pdf")
        target = self.folders["documents"] / "cv.pdf"
        error = OSError(0, "other drive", None, OTHER_DRIVE)
        with mock.patch("os.rename", side_effect=error):
            with open(file):
                with self.assertRaises(PermissionError):
                    move_file(file, target)
            self.assertTrue(file.exists())
            self.assertFalse(target.exists())

            move_file(file, target)
        self.assertFalse(file.exists())
        self.assertEqual(target.read_text(), "cv.pdf")


if __name__ == "__main__":
    unittest.main()
