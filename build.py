import os
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

from thebutton.folders import get_user_folders

ROOT = Path(__file__).parent
EXE = ROOT / "dist" / "TheButton.exe"


def build():
    PyInstaller.__main__.run([
        str(ROOT / "thebutton" / "__main__.py"),
        "--name", "TheButton",
        "--onefile",
        "--windowed",  # no black console window behind the button
        "--paths", str(ROOT),
        "--noconfirm",
    ])


def make_shortcut(target, shortcut):
    # python can't make .lnk files by itself, the WScript.Shell object can
    script = (
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:SHORTCUT);"
        "$s.TargetPath = $env:TARGET;"
        "$s.Save()"
    )
    env = {**os.environ, "SHORTCUT": str(shortcut), "TARGET": str(target)}
    subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env, check=True)


if __name__ == "__main__":
    build()
    if "--shortcut" in sys.argv:
        shortcut = get_user_folders()["desktop"] / "TheButton.lnk"
        make_shortcut(EXE, shortcut)
        print(f"shortcut created: {shortcut}")
