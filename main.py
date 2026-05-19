"""
File Organizer - Automatically sorts files into folders by extension type.
Monitors a directory and organizes files into categorized subfolders.
"""

import os
import sys
import time
import shutil
import threading
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from colorama import Fore, Style, init
init()

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".h", ".go", ".rs", ".rb", ".php", ".json", ".xml", ".yaml", ".yml", ".toml", ".sql", ".sh", ".bat"],
    "Executables": [".exe", ".msi", ".dmg", ".app", ".deb", ".rpm", ".apk"],
    "Fonts": [".ttf", ".otf", ".woff", ".woff2", ".eot"],
    "3D": [".obj", ".fbx", ".stl", ".blend", ".dae"],
    "Other": []
}

DEFAULT_WATCH_INTERVAL = 5.0

# ─────────────────────────────────────────────────────────────────────────────
#  STATE
# ─────────────────────────────────────────────────────────────────────────────
stats = {"moved": 0, "skipped": 0, "errors": 0, "total_scanned": 0}
stats_lock = threading.Lock()
print_lock = threading.Lock()

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log(log_type: str, message: str):
    timestamp = get_timestamp()
    with print_lock:
        if log_type == "COP":
            tag = f"{Fore.GREEN}COP{Style.RESET_ALL}"
        elif log_type == "DBG":
            tag = f"{Fore.RED}DBG{Style.RESET_ALL}"
        elif log_type == "WAR":
            tag = f"{Fore.YELLOW}WAR{Style.RESET_ALL}"
        elif log_type == "INF":
            tag = f"{Fore.BLUE}INF{Style.RESET_ALL}"
        elif log_type == "SYS":
            tag = f"{Fore.MAGENTA}SYS{Style.RESET_ALL}"
        else:
            tag = f"{Fore.WHITE}{log_type}{Style.RESET_ALL}"
        print(f"{Fore.WHITE}{timestamp}{Style.RESET_ALL}  {tag}  {Fore.WHITE}{message}{Style.RESET_ALL}")

def get_category(extension: str) -> str:
    ext = extension.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"

def organize_file(file_path: Path, target_dir: Path, dry_run: bool = False) -> bool:
    try:
        ext = file_path.suffix
        if not ext:
            return False

        category = get_category(ext)
        dest_folder = target_dir / category
        dest_file = dest_folder / file_path.name

        # Handle duplicate names
        if dest_file.exists():
            stem = file_path.stem
            counter = 1
            while dest_file.exists():
                dest_file = dest_folder / f"{stem}_{counter}{ext}"
                counter += 1

        if dry_run:
            log("INF", f"[DRY] {file_path.name} -> {category}/")
            return True

        dest_folder.mkdir(parents=True, exist_ok=True)
        shutil.move(str(file_path), str(dest_file))

        with stats_lock:
            stats["moved"] += 1

        log("COP", f"{file_path.name} -> {category}/")
        return True

    except PermissionError:
        with stats_lock:
            stats["errors"] += 1
        log("WAR", f"{file_path.name} | Permission denied")
        return False
    except Exception as e:
        with stats_lock:
            stats["errors"] += 1
        log("DBG", f"{file_path.name} | {str(e)[:40]}")
        return False

# ─────────────────────────────────────────────────────────────────────────────
#  MODES
# ─────────────────────────────────────────────────────────────────────────────
def organize_once(source_dir: Path, target_dir: Path, dry_run: bool = False):
    """Organize all files in source directory once."""
    files = [f for f in source_dir.iterdir() if f.is_file()]

    if not files:
        log("INF", "No files to organize")
        return

    stats["total_scanned"] = len(files)
    log("SYS", f"Found {len(files)} files")
    print("")

    for f in files:
        organize_file(f, target_dir, dry_run)

    print("")
    log("INF", f"Done | Moved {stats['moved']} | Skipped {stats['skipped']} | Errors {stats['errors']}")

def watch_mode(source_dir: Path, target_dir: Path, interval: float):
    """Continuously watch directory and organize new files."""
    log("SYS", f"Watching {source_dir} every {interval}s")
    log("INF", "Press Ctrl+C to stop")
    print("")

    seen_files = set()

    # Initial scan
    for f in source_dir.iterdir():
        if f.is_file():
            seen_files.add(f.name)

    log("INF", f"Initial files tracked | {len(seen_files)}")

    while True:
        time.sleep(interval)
        current_files = set()

        for f in source_dir.iterdir():
            if f.is_file():
                current_files.add(f.name)
                if f.name not in seen_files:
                    organize_file(f, target_dir)
                    seen_files.add(f.name)

def undo_organize(target_dir: Path, source_dir: Path):
    """Move all files from category folders back to source."""
    moved_back = 0
    for category in CATEGORIES.keys():
        cat_dir = target_dir / category
        if not cat_dir.exists():
            continue
        for f in cat_dir.iterdir():
            if f.is_file():
                dest = source_dir / f.name
                if dest.exists():
                    stem = f.stem
                    counter = 1
                    while dest.exists():
                        dest = source_dir / f"{stem}_{counter}{f.suffix}"
                        counter += 1
                shutil.move(str(f), str(dest))
                moved_back += 1
                log("COP", f"{f.name} <- {category}/")

    log("INF", f"Restored {moved_back} files")

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if os.name == "nt":
        os.system("")

    os.system('cls' if os.name == 'nt' else 'clear')
    print("")

    # Mode selection
    print(f"{Fore.LIGHTBLACK_EX}  Modes:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  1 - Organize once{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  2 - Watch mode (continuous){Style.RESET_ALL}")
    print(f"{Fore.WHITE}  3 - Dry run (preview only){Style.RESET_ALL}")
    print(f"{Fore.WHITE}  4 - Undo (move files back){Style.RESET_ALL}")
    print("")

    mode = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Select mode: ").strip()

    # Directory input
    dir_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Directory to organize (Default: current): ").strip()
    source_dir = Path(dir_input) if dir_input else Path(".")

    if not source_dir.exists():
        log("DBG", f"Directory not found | {source_dir}")
        return

    # Target directory (where organized folders go)
    target_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Output directory (Default: same as source): ").strip()
    target_dir = Path(target_input) if target_input else source_dir

    print("")
    log("SYS", f"Source | {source_dir.resolve()}")
    log("SYS", f"Target | {target_dir.resolve()}")
    log("SYS", f"Categories | {len(CATEGORIES)}")
    print("")

    if mode == "1":
        organize_once(source_dir, target_dir)
    elif mode == "2":
        try:
            interval_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Watch interval seconds (Default: {DEFAULT_WATCH_INTERVAL}): ").strip()
            interval = float(interval_input) if interval_input else DEFAULT_WATCH_INTERVAL
        except ValueError:
            interval = DEFAULT_WATCH_INTERVAL
        watch_mode(source_dir, target_dir, interval)
    elif mode == "3":
        organize_once(source_dir, target_dir, dry_run=True)
    elif mode == "4":
        undo_organize(target_dir, source_dir)
    else:
        log("DBG", "Invalid mode")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("")
        log("WAR", "Stopped")
