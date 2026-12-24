# Automated File Organizer & Cleanup Utility

**Datheon Python Programming Internship — Task 3**

[![Live Web Demo](https://img.shields.io/badge/Live%20Demo-Vercel-1d4ed8?style=for-the-badge)](https://automated-file-organizer-cleanup-ut.vercel.app)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Open%20in-Codespaces-181717?style=for-the-badge&logo=github)](https://codespaces.new/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility)

### Direct Web Links

- **Live Web Demo (Interactive Browser Preview):** https://automated-file-organizer-cleanup-ut.vercel.app
- **GitHub Repository:** https://github.com/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility
- **Source Code (`organizer.py`):** https://github.com/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility/blob/main/organizer.py
- **Unit Tests (`tests/test_organizer.py`):** https://github.com/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility/blob/main/tests/test_organizer.py
- **Open in GitHub Codespaces (Run Python in Browser):** https://codespaces.new/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility

A safe, modular, console-based Python 3 automation utility that scans cluttered directories (such as the Windows `Downloads` folder), classifies files by extension, dynamically creates category folders, prevents duplicate overwrites through automatic renaming, previews changes in dry-run mode, logs every action to `organizer.log`, and prints a formatted execution summary.

> **Interactive Web Demo:** Try the [live web demo](https://automated-file-organizer-cleanup-ut.vercel.app) to test extension categorization, duplicate renaming, dry-run previews, simulated `PermissionError` handling, and downloadable `organizer.log` output directly in your browser (100% client-side; no files are uploaded or modified on disk). For real file organization, run `python organizer.py` locally or in Codespaces.

---

## Problem Statement

Directories like `Downloads` quickly accumulate mixed PDFs, images, videos, archives, audio files, scripts, and miscellaneous files. Manually sorting them is time-consuming and error-prone. This utility automates file organization safely while ensuring no files are accidentally overwritten or deleted.

---

## Key Features

- **Flexible Directory Selection:** Use the default `Downloads` folder or enter any custom directory path manually with validation.
- **Automatic File Categorization:** Sorts files into 7 categories (`Documents`, `Images`, `Videos`, `Audio`, `Archives`, `Code`, and `Others`) using case-insensitive extension matching.
- **Dynamic Folder Creation:** Creates category folders only when at least one file belongs to that category (never during dry-run previews).
- **Non-Recursive Single-Level Scanning:** Uses `os.scandir()` to ignore subdirectories (including previously created category folders) and avoid reprocessing organized files.
- **Safe File Movement (`shutil.move`):** Uses `shutil.move(src, dst, copy_function=shutil.copy2)` with explicit unique destination paths so existing files are never overwritten or deleted.
- **Duplicate Filename Detection & Renaming:** Automatically renames colliding files (e.g., `report.pdf` → `report_1.pdf` → `report_2.pdf`, and preserves compound archive suffixes like `data.tar.gz` → `data_1.tar.gz`).
- **Protected & Hidden File Safety:** Skips hidden files (dotfiles and Windows `FILE_ATTRIBUTE_HIDDEN`), symbolic links, `organizer.log`, and organizer source/configuration files when targeting the script directory.
- **Dry-Run Preview Mode:** Simulates the entire organization plan without creating folders or moving files.
- **Explicit Confirmation:** Prompts `[y/N]` before moving any files.
- **Robust Exception Handling:** Handles `FileNotFoundError`, `PermissionError`, `FileExistsError`, `shutil.SameFileError`, `shutil.SpecialFileError`, `shutil.Error`, `OSError`, and unexpected errors per file so one failure never stops the rest of the batch.
- **Structured Logging:** Records timestamps, action types, source paths, destination paths, skipped reasons, and errors to `organizer.log`.
- **Formatted Execution Summary:** Displays dynamic counts of scanned, organized, skipped, and failed items along with a per-category breakdown.

---

## Technologies Used

- **Python 3** (Standard Library only — zero third-party dependencies)
- `os` — single-level scanning (`os.scandir()`), environment expansion, file attributes
- `shutil` — safe file moving (`shutil.move()`, `shutil.copy2`) and terminal sizing (`shutil.get_terminal_size()`)
- `pathlib` — cross-platform path handling and validation
- `logging` — persistent UTF-8 activity logging to `organizer.log`
- `datetime` — event timestamps
- `stat` — Windows hidden file attribute checks
- `unittest` — isolated automated testing with `tempfile`

---

## File Categorization Rules

| Category | Extensions |
| --- | --- |
| **Documents** | `.pdf`, `.doc`, `.docx`, `.txt`, `.ppt`, `.pptx`, `.xls`, `.xlsx`, `.csv` |
| **Images** | `.jpg`, `.jpeg`, `.png`, `.gif`, `.svg`, `.webp`, `.bmp` |
| **Videos** | `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv` |
| **Audio** | `.mp3`, `.wav`, `.aac`, `.flac` |
| **Archives** | `.zip`, `.rar`, `.7z`, `.tar`, `.gz` |
| **Code** | `.py`, `.java`, `.cpp`, `.js`, `.html`, `.css`, `.json`, `.sql` |
| **Others** | Any extension not listed above, or files with no extension |

---

## Project Folder Structure

```text
Automated-File-Organizer-Cleanup-Utility/
├── organizer.py        # Main modular utility and interactive CLI
├── organizer.log       # Runtime log file (generated on run; ignored by Git)
├── README.md           # Project documentation & direct web links
├── requirements.txt    # Dependency notes (standard library only)
├── vercel.json         # Static deployment config for the live web demo
├── .gitignore          # Ignores logs, caches, venvs, and temp test artifacts
├── tests/
│   └── test_organizer.py   # Isolated unit tests covering core & edge cases
└── web/
    ├── index.html      # Interactive browser demo UI
    ├── styles.css      # Responsive styling
    └── app.js          # Client-side organizer simulator & log generator
```

---

## Installation

1. Ensure **Python 3.8 or newer** is installed:
   ```bash
   python --version
   ```
2. Clone the repository and navigate into the project directory:
   ```bash
   git clone https://github.com/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility.git
   cd Automated-File-Organizer-Cleanup-Utility
   ```
3. No extra packages are required. You can still inspect `requirements.txt` for details.

---

## How to Run

Execute the program from the repository root:

```bash
python organizer.py
```

### Interactive Menu Options

1. **Select directory** — Choose your default `Downloads` folder or type any custom path manually.
2. **Preview organization (Dry-run)** — View every planned move and duplicate rename without modifying any files or folders.
3. **Organize files** — Shows a preview first and asks for confirmation (`[y/N]`) before safely moving files.
4. **View execution summary** — Re-display the report from the latest preview or run.
5. **Exit** — Safely close the program.

---

## Selecting a Directory

- Enter `1` to select your user `Downloads` folder automatically.
- Enter `2` to paste or type any custom folder path (quotes around paths copied from Windows Explorer are stripped automatically).
- Invalid, non-existent, non-directory, or unreadable paths display a clear error message and prompt you again without crashing.

---

## Dry-Run Mode

Before moving any files, select **Option 2** (or proceed to **Option 3**, which also runs a preview first). Dry-run mode:

- Scans the selected directory and detects duplicates.
- Shows exact destinations such as `report.pdf -> Documents/report_1.pdf [renamed duplicate]`.
- Does **not** create any category folders or move any files.
- Logs preview entries with `ACTION=DRY-RUN` in `organizer.log`.

---

## Exception Handling

Each file operation is wrapped in targeted exception handling for:

- `FileNotFoundError`
- `PermissionError`
- `FileExistsError`
- `shutil.SameFileError`
- `shutil.SpecialFileError`
- `shutil.Error`
- `OSError`
- Unexpected `Exception`

If one file fails (for example, it is open in another program or lacks permissions), the utility logs the error, increments the failed count, and **continues organizing the remaining files**.

---

## Logging Functionality

All events are appended to `organizer.log` using Python's `logging` module with UTF-8 encoding:

```text
2026-12-24 05:15:10 | INFO    | ACTION=ORGANIZE_START | SRC=C:\tmp\demo | DETAIL=Started organize operation | TIME=2026-12-24 05:15:10
2026-12-24 05:15:10 | INFO    | ACTION=MOVED | SRC=C:\tmp\demo\report.pdf | DST=C:\tmp\demo\Documents\report_1.pdf | DETAIL=Moved to Documents (renamed duplicate) | TIME=2026-12-24 05:15:10
2026-12-24 05:15:10 | INFO    | ACTION=SKIPPED | SRC=C:\tmp\demo\.hidden | DETAIL=Hidden file skipped | TIME=2026-12-24 05:15:10
2026-12-24 05:15:10 | ERROR   | ACTION=FAILED | SRC=C:\tmp\demo\locked.pdf | DST=C:\tmp\demo\Documents\locked.pdf | DETAIL=PermissionError: Access denied | TIME=2026-12-24 05:15:10
```

---

## Running Tests

Tests run inside isolated temporary directories via `tempfile.TemporaryDirectory`, so your real files and `Downloads` folder are never touched:

```bash
python -m unittest discover -s tests -v
```

---

## Example Output

```text
AUTOMATED FILE ORGANIZER
--------------------------------
Total files scanned: 10
Successfully organized: 8
Skipped files: 2
Failed operations: 0
--------------------------------

Documents: 2
Images: 1
Videos: 1
Audio: 1
Archives: 1
Code: 1
Others: 1

Log file: C:\path\to\Automated-File-Organizer-Cleanup-Utility\organizer.log
```

---

## Author

- **Name:** Surbhi Singh
- **Internship:** Datheon Python Programming Internship — Task 3
- **GitHub:** https://github.com/surbhisingh-07
