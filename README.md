# File Organizer

Automatically sorts files into categorized folders by extension. Supports one-time organization, continuous watch mode, dry run preview, and undo. No config files needed.

---

## Features

- Sorts files into 10 categories (Images, Videos, Audio, Documents, Archives, Code, Executables, Fonts, 3D, Other)
- Watch mode for continuous monitoring
- Dry run to preview changes without moving anything
- Undo mode to restore files to original location
- Handles duplicate filenames automatically
- Custom source and target directories
- Cross-platform (Windows, Linux, macOS)

---

## Requirements

- Python 3.8+
- colorama

---

## Installation

```bash
git clone https://github.com/yourusername/file-organizer.git
cd file-organizer
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

Interactive prompts:

```
  Modes:
  1 - Organize once
  2 - Watch mode (continuous)
  3 - Dry run (preview only)
  4 - Undo (move files back)

[?] Select mode:
[?] Directory to organize (Default: current):
[?] Output directory (Default: same as source):
```

---

## Modes

### Mode 1 - Organize Once

Scans the source directory and moves all files into category subfolders immediately.

```
12:04:31  SYS  Found 47 files

12:04:31  COP  photo.png -> Images/
12:04:31  COP  report.pdf -> Documents/
12:04:31  COP  song.mp3 -> Audio/
12:04:31  COP  main.py -> Code/

12:04:31  INF  Done | Moved 47 | Skipped 0 | Errors 0
```

### Mode 2 - Watch Mode

Monitors the directory continuously. New files added after start are automatically sorted.

```
[?] Watch interval seconds (Default: 5.0):

12:04:31  SYS  Watching C:\Users\You\Downloads every 5.0s
12:04:31  INF  Initial files tracked | 12
12:04:36  COP  newfile.zip -> Archives/
```

### Mode 3 - Dry Run

Shows what would happen without actually moving files.

```
12:04:31  INF  [DRY] photo.png -> Images/
12:04:31  INF  [DRY] video.mp4 -> Videos/
```

### Mode 4 - Undo

Moves all files from category folders back to the source directory.

```
12:04:31  COP  photo.png <- Images/
12:04:31  COP  report.pdf <- Documents/
12:04:31  INF  Restored 47 files
```

---

## Categories

| Category    | Extensions                                                    |
|-------------|---------------------------------------------------------------|
| Images      | .jpg .jpeg .png .gif .bmp .svg .webp .ico .tiff             |
| Videos      | .mp4 .mkv .avi .mov .wmv .flv .webm .m4v                    |
| Audio       | .mp3 .wav .flac .aac .ogg .wma .m4a .opus                   |
| Documents   | .pdf .doc .docx .txt .rtf .odt .xls .xlsx .ppt .pptx .csv  |
| Archives    | .zip .rar .7z .tar .gz .bz2 .xz .iso                        |
| Code        | .py .js .ts .html .css .java .cpp .c .go .rs .rb .php .json |
| Executables | .exe .msi .dmg .app .deb .rpm .apk                          |
| Fonts       | .ttf .otf .woff .woff2 .eot                                 |
| 3D          | .obj .fbx .stl .blend .dae                                  |
| Other       | Everything else                                               |

---

## Duplicate Handling

If a file with the same name already exists in the destination folder, a counter suffix is added:

```
photo.png -> Images/photo.png
photo.png -> Images/photo_1.png
photo.png -> Images/photo_2.png
```

---

## File Structure

```
file-organizer/
  main.py            - Main script
  requirements.txt   - Dependencies
  README.md          - This file
```

---

## License

MIT
