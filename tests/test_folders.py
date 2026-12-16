import unittest
import winreg
from pathlib import Path
from unittest import mock

from tidybutton.folders import REGISTRY_NAMES, get_user_folders


class FoldersTests(unittest.TestCase):
    def test_all_folders_found(self):
        folders = get_user_folders()
        self.assertEqual(set(folders), set(REGISTRY_NAMES))

    def test_missing_entry_uses_profile_folder(self):
        real_query = winreg.QueryValueEx

        def query(key, name):
            if name == REGISTRY_NAMES["downloads"]:
                raise FileNotFoundError
            return real_query(key, name)

        with mock.patch.dict("os.environ", {"USERPROFILE": r"C:\Users\someone"}):
            with mock.patch("winreg.QueryValueEx", query):
                folders = get_user_folders()
        self.assertEqual(folders["downloads"], Path(r"C:\Users\someone\Downloads"))


if __name__ == "__main__":
    unittest.main()
