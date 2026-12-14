import os
import winreg
from pathlib import Path

# Windows keeps the real location of the user folders here. They can be moved
# (OneDrive does it with Desktop, Pictures and Documents), so C:\Users\me\Desktop
# isn't always the desktop.
SHELL_FOLDERS = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"

REGISTRY_NAMES = {
    "desktop": "Desktop",
    "pictures": "My Pictures",
    "documents": "Personal",
    "videos": "My Video",
    "music": "My Music",
    "downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
}


def get_user_folders():
    home = Path(os.environ["USERPROFILE"])
    folders = {}
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, SHELL_FOLDERS) as key:
        for name, registry_name in REGISTRY_NAMES.items():
            try:
                value, _ = winreg.QueryValueEx(key, registry_name)
            except FileNotFoundError:
                # so a missing entry doesn't crash the app
                folders[name] = home / name.capitalize()
                continue
            # values look like %USERPROFILE%\Music
            folders[name] = Path(os.path.expandvars(value))
    return folders


if __name__ == "__main__":
    for name, path in get_user_folders().items():
        print(f"{name}: {path}")
