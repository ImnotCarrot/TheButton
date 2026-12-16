import os
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo,
)

from tidybutton import __version__
from tidybutton.folders import get_user_folders

ROOT = Path(__file__).parent
EXE = ROOT / "dist" / "TidyButton.exe"
ICON = ROOT / "tidybutton" / "icon.ico"
VERSION_FILE = ROOT / "build" / "version.txt"


def write_version_file():
    # windows shows this in the properties of the exe
    numbers = (*map(int, __version__.split(".")), 0)
    texts = {
        "FileDescription": "TidyButton",
        "ProductName": "TidyButton",
        "FileVersion": __version__,
        "ProductVersion": __version__,
        "OriginalFilename": EXE.name,
        "LegalCopyright": "Copyright (c) 2026 ImnotCarrot",
    }
    info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[
            StringFileInfo([StringTable("040904B0", [StringStruct(*text) for text in texts.items()])]),
            VarFileInfo([VarStruct("Translation", [0x0409, 1200])]),
        ],
    )
    VERSION_FILE.parent.mkdir(exist_ok=True)
    VERSION_FILE.write_text(str(info), encoding="utf-8")


def build():
    write_version_file()
    PyInstaller.__main__.run([
        str(ROOT / "tidybutton" / "__main__.py"),
        "--name", "TidyButton",
        "--onefile",
        "--windowed",  # no black console window behind the button
        "--icon", str(ICON),
        "--version-file", str(VERSION_FILE),
        "--add-data", f"{ICON}{os.pathsep}tidybutton",  # the window needs it too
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
        shortcut = get_user_folders()["desktop"] / "TidyButton.lnk"
        make_shortcut(EXE, shortcut)
        print(f"shortcut created: {shortcut}")
