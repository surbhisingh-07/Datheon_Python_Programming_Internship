"""Automated File Organizer & Cleanup Utility.

Datheon Python Programming Internship - Task 3.

Scans a target directory (non-recursively), categorizes files by extension,
safely moves them into dynamically created category folders using shutil.move(),
renames duplicates without overwriting, supports dry-run previews, logs every
operation to organizer.log, and prints a formatted execution summary.

Reference notes applied from the Python `shutil` documentation:
- `shutil.move(src, dst, copy_function=shutil.copy2)` accepts path-like objects
  and falls back from `os.rename()` to `copy2` + remove on cross-filesystem moves.
  Because `os.rename()` semantics can overwrite an existing destination file, this
  utility always resolves a unique destination file path before calling move.
- `shutil.get_terminal_size(fallback=(80, 24))` is used to size console dividers.
"""

from __future__ import annotations

import logging
import os
import shutil
import stat
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

# Default path to the log file stored alongside organizer.py
SCRIPT_DIR: Path = Path(__file__).resolve().parent
SCRIPT_PATH: Path = Path(__file__).resolve()
DEFAULT_LOG_FILE: Path = SCRIPT_DIR / "organizer.log"
LOGGER_NAME: str = "automated_file_organizer"

# Exact file categorization rules defined for Task 3
CATEGORY_EXTENSIONS: Dict[str, List[str]] = {
    "Documents": [
        ".pdf",
        ".doc",
        ".docx",
        ".txt",
        ".ppt",
        ".pptx",
        ".xls",
        ".xlsx",
        ".csv",
    ],
    "Images": [
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".svg",
        ".webp",
        ".bmp",
    ],
    "Videos": [
        ".mp4",
        ".mkv",
        ".avi",
        ".mov",
        ".wmv",
    ],
    "Audio": [
        ".mp3",
        ".wav",
        ".aac",
        ".flac",
    ],
    "Archives": [
        ".zip",
        ".rar",
        ".7z",
        ".tar",
        ".gz",
    ],
    "Code": [
        ".py",
        ".java",
        ".cpp",
        ".js",
        ".html",
        ".css",
        ".json",
        ".sql",
    ],
}

DEFAULT_CATEGORY: str = "Others"
CATEGORY_ORDER: List[str] = list(CATEGORY_EXTENSIONS.keys()) + [DEFAULT_CATEGORY]

# Build a fast lowercase extension -> category lookup dictionary
EXTENSION_TO_CATEGORY: Dict[str, str] = {
    ext.lower(): category
    for category, extensions in CATEGORY_EXTENSIONS.items()
    for ext in extensions
}

# Compound archive suffixes preserved cleanly when renaming duplicates
COMPOUND_SUFFIXES: Tuple[str, ...] = (".tar.gz", ".tar.bz2", ".tar.xz")

# Project files protected if someone runs the organizer on the script's own folder
PROJECT_CONFIG_NAMES: Set[str] = {
    "organizer.py",
    "organizer.log",
    "requirements.txt",
    "README.md",
    ".gitignore",
    "test_organizer.py",
}


def get_divider(char: str = "-", max_width: int = 64) -> str:
    """Return a console divider line sized neatly to the terminal width."""
    term_width = shutil.get_terminal_size(fallback=(80, 24)).columns
    width = max(32, min(term_width - 2, max_width))
    return char * width


def setup_logger(log_file: Path = DEFAULT_LOG_FILE) -> logging.Logger:
    """Configure and return the file logger writing to organizer.log."""
    log_path = Path(log_file).resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Check whether a handler for this exact log file already exists
    for handler in list(logger.handlers):
        if isinstance(handler, logging.FileHandler):
            existing_path = Path(handler.baseFilename).resolve()
            if existing_path == log_path:
                return logger
            logger.removeHandler(handler)
            handler.close()

    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def log_activity(
    action: str,
    source: Optional[Path] = None,
    destination: Optional[Path] = None,
    message: str = "",
    level: str = "INFO",
    logger: Optional[logging.Logger] = None,
) -> None:
    """Log a structured file-organizer event with timestamp, paths, and status."""
    active_logger = logger or setup_logger()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    parts = [f"ACTION={action.upper()}"]
    if source is not None:
        parts.append(f"SRC={source}")
    if destination is not None:
        parts.append(f"DST={destination}")
    if message:
        parts.append(f"DETAIL={message}")
    parts.append(f"TIME={timestamp}")

    log_line = " | ".join(parts)
    level_upper = level.upper()

    if level_upper == "ERROR":
        active_logger.error(log_line)
    elif level_upper == "WARNING":
        active_logger.warning(log_line)
    elif level_upper == "DEBUG":
        active_logger.debug(log_line)
    else:
        active_logger.info(log_line)


def is_hidden_file(path: Path) -> bool:
    """Return True if a file is hidden via dotfile naming or Windows attributes."""
    if path.name.startswith("."):
        return True

    # Windows FILE_ATTRIBUTE_HIDDEN check (safe no-op on POSIX)
    hidden_flag = getattr(stat, "FILE_ATTRIBUTE_HIDDEN", 0)
    if hidden_flag:
        try:
            file_stat = os.stat(path, follow_symlinks=False)
            attributes = getattr(file_stat, "st_file_attributes", 0)
            if attributes & hidden_flag:
                return True
        except OSError:
            return False

    return False


def validate_directory_path(raw_path: str) -> Tuple[Optional[Path], str]:
    """Validate a candidate directory path string without raising exceptions.

    Returns:
        (resolved_path, error_message) where error_message is empty on success.
    """
    cleaned = raw_path.strip().strip('"').strip("'")
    if not cleaned:
        return None, "No directory path was provided."

    try:
        expanded = Path(os.path.expandvars(cleaned)).expanduser()
        if not expanded.exists():
            return None, f"Directory does not exist: {expanded}"
        if not expanded.is_dir():
            return None, f"Path is not a directory: {expanded}"
        resolved = expanded.resolve()
        # Quick readability check
        with os.scandir(resolved):
            pass
        return resolved, ""
    except PermissionError:
        return None, f"Permission denied when accessing directory: {cleaned}"
    except OSError as exc:
        return None, f"Invalid or inaccessible path ({cleaned}): {exc}"


def get_downloads_directory() -> Path:
    """Return the current user's default Downloads directory path."""
    return Path.home() / "Downloads"


def select_directory(default_dir: Optional[Path] = None) -> Optional[Path]:
    """Interactively prompt the user to select or enter a directory to organize."""
    downloads_dir = get_downloads_directory()
    print()
    print("Select Target Directory")
    print(get_divider("-"))
    print(f"  1. Use default Downloads folder ({downloads_dir})")
    print("  2. Enter a custom folder path manually")
    if default_dir is not None:
        print(f"  3. Keep current directory ({default_dir})")
    print("  0. Cancel")
    print()

    while True:
        choice = input("Choose an option: ").strip()

        if choice == "0":
            return None

        if choice == "1":
            candidate = str(downloads_dir)
        elif choice == "2":
            candidate = input("Enter full folder path: ").strip()
        elif choice == "3" and default_dir is not None:
            return default_dir
        else:
            print("Invalid choice. Please enter a valid menu option.")
            continue

        resolved, error = validate_directory_path(candidate)
        if error:
            print(f"[ERROR] {error}")
            continue

        print(f"[OK] Selected directory: {resolved}")
        return resolved


def get_file_category(file_path: Path | str) -> str:
    """Determine the category folder name for a file based on its extension."""
    path = Path(file_path)
    extension = path.suffix.lower()
    if not extension:
        return DEFAULT_CATEGORY
    return EXTENSION_TO_CATEGORY.get(extension, DEFAULT_CATEGORY)


def _split_filename(filename: str) -> Tuple[str, str]:
    """Split filename into (stem, suffix), preserving compound archive suffixes."""
    lower_name = filename.lower()
    for compound in COMPOUND_SUFFIXES:
        if lower_name.endswith(compound) and len(filename) > len(compound):
            split_index = len(filename) - len(compound)
            return filename[:split_index], filename[split_index:]
    path = Path(filename)
    return path.stem, path.suffix


def generate_unique_filename(
    destination_dir: Path,
    filename: str,
    reserved_names: Optional[Set[str]] = None,
) -> Path:
    """Return a non-colliding destination path inside destination_dir.

    If report.pdf already exists, generates report_1.pdf, report_2.pdf, etc.
    Never overwrites existing files. Uses reserved_names (lowercase) to avoid
    collisions during dry-run previews as well.
    """
    destination_dir = Path(destination_dir)
    reserved = reserved_names if reserved_names is not None else set()

    candidate = destination_dir / filename
    if not candidate.exists() and candidate.name.lower() not in reserved:
        return candidate

    stem, suffix = _split_filename(filename)
    counter = 1
    while True:
        new_name = f"{stem}_{counter}{suffix}"
        candidate = destination_dir / new_name
        if not candidate.exists() and new_name.lower() not in reserved:
            return candidate
        counter += 1


def _build_protected_paths(
    target_dir: Path,
    log_file: Optional[Path] = None,
    extra_protected: Optional[Iterable[Path]] = None,
) -> Set[Path]:
    """Collect absolute file paths that must never be moved or classified."""
    protected: Set[Path] = {SCRIPT_PATH}

    active_log = Path(log_file).resolve() if log_file else DEFAULT_LOG_FILE.resolve()
    protected.add(active_log)
    protected.add((target_dir / "organizer.log").resolve())

    # If the user points the organizer at its own folder, protect project files
    if target_dir.resolve() == SCRIPT_DIR:
        for name in PROJECT_CONFIG_NAMES:
            protected.add((SCRIPT_DIR / name).resolve())

    if extra_protected:
        for path in extra_protected:
            protected.add(Path(path).resolve())

    return protected


def scan_directory(
    target_dir: Path | str,
    log_file: Optional[Path] = None,
    extra_protected: Optional[Iterable[Path]] = None,
    skip_hidden: bool = True,
    logger: Optional[logging.Logger] = None,
) -> Tuple[List[Path], List[Dict[str, str]], List[Dict[str, str]]]:
    """Scan a single directory level using os.scandir().

    Ignores subdirectories (including previously created category folders),
    organizer log/source/config files, and hidden files (when skip_hidden=True).

    Returns:
        (eligible_files, skipped_items, failed_items)
    """
    target_path, error = validate_directory_path(str(target_dir))
    if target_path is None:
        raise FileNotFoundError(error)

    protected_paths = _build_protected_paths(
        target_path,
        log_file=log_file,
        extra_protected=extra_protected,
    )

    eligible_files: List[Path] = []
    skipped_items: List[Dict[str, str]] = []
    failed_items: List[Dict[str, str]] = []

    try:
        with os.scandir(target_path) as entries:
            sorted_entries = sorted(entries, key=lambda e: e.name.lower())
    except (FileNotFoundError, PermissionError, OSError) as exc:
        log_activity(
            "SCAN_FAILED",
            source=target_path,
            message=f"{type(exc).__name__}: {exc}",
            level="ERROR",
            logger=logger,
        )
        raise

    for entry in sorted_entries:
        entry_path = Path(entry.path)
        try:
            # Ignore subdirectories so we never recursively touch category folders
            if entry.is_dir(follow_symlinks=False):
                continue

            # Ignore symlinks rather than following/moving link targets unexpectedly
            if entry.is_symlink():
                reason = "Symbolic link skipped for safety"
                skipped_items.append({"path": str(entry_path), "reason": reason})
                log_activity(
                    "SKIPPED",
                    source=entry_path,
                    message=reason,
                    level="INFO",
                    logger=logger,
                )
                continue

            if not entry.is_file(follow_symlinks=False):
                reason = "Non-regular file skipped"
                skipped_items.append({"path": str(entry_path), "reason": reason})
                log_activity(
                    "SKIPPED",
                    source=entry_path,
                    message=reason,
                    level="INFO",
                    logger=logger,
                )
                continue

            resolved_entry = entry_path.resolve()

            # Never move organizer source code, configuration, or log files
            if (
                resolved_entry in protected_paths
                or entry.name.lower() == "organizer.log"
            ):
                reason = "Protected organizer/log file"
                skipped_items.append({"path": str(entry_path), "reason": reason})
                log_activity(
                    "SKIPPED",
                    source=entry_path,
                    message=reason,
                    level="INFO",
                    logger=logger,
                )
                continue

            if skip_hidden and is_hidden_file(entry_path):
                reason = "Hidden file skipped"
                skipped_items.append({"path": str(entry_path), "reason": reason})
                log_activity(
                    "SKIPPED",
                    source=entry_path,
                    message=reason,
                    level="INFO",
                    logger=logger,
                )
                continue

            eligible_files.append(entry_path)

        except (FileNotFoundError, PermissionError, OSError) as exc:
            err_msg = f"{type(exc).__name__}: {exc}"
            failed_items.append({"path": str(entry_path), "error": err_msg})
            log_activity(
                "FAILED",
                source=entry_path,
                message=f"Could not inspect entry - {err_msg}",
                level="ERROR",
                logger=logger,
            )

    return eligible_files, skipped_items, failed_items


def create_category_folders(
    base_dir: Path,
    categories: Iterable[str],
    logger: Optional[logging.Logger] = None,
) -> Dict[str, Path]:
    """Dynamically create only the required category folders inside base_dir."""
    created_folders: Dict[str, Path] = {}
    base_path = Path(base_dir)

    for category in sorted(set(categories)):
        folder_path = base_path / category
        try:
            folder_existed = folder_path.exists()
            folder_path.mkdir(parents=True, exist_ok=True)
            created_folders[category] = folder_path
            if not folder_existed:
                log_activity(
                    "FOLDER_CREATED",
                    destination=folder_path,
                    message=f"Created category folder '{category}'",
                    level="INFO",
                    logger=logger,
                )
        except (PermissionError, FileExistsError, OSError) as exc:
            log_activity(
                "FAILED",
                destination=folder_path,
                message=f"Could not create folder '{category}' - {type(exc).__name__}: {exc}",
                level="ERROR",
                logger=logger,
            )
            raise

    return created_folders


def organize_files(
    target_dir: Path | str,
    dry_run: bool = False,
    log_file: Optional[Path] = None,
    skip_hidden: bool = True,
    extra_protected: Optional[Iterable[Path]] = None,
) -> Dict[str, object]:
    """Scan, categorize, and optionally move files safely into category folders.

    Args:
        target_dir: Directory whose top-level files should be organized.
        dry_run: If True, previews all planned actions without creating folders
                 or moving any files.
        log_file: Optional custom path for organizer.log.
        skip_hidden: If True, skips dotfiles and Windows hidden files safely.
        extra_protected: Additional absolute paths to never move.

    Returns:
        Dictionary containing counts, category breakdown, planned/moved actions,
        skipped files, and failed operations.
    """
    active_log_file = Path(log_file) if log_file is not None else DEFAULT_LOG_FILE
    logger = setup_logger(active_log_file)

    mode_label = "DRY-RUN" if dry_run else "ORGANIZE"
    result: Dict[str, object] = {
        "directory": str(target_dir),
        "dry_run": dry_run,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_scanned": 0,
        "organized_count": 0,
        "skipped_count": 0,
        "failed_count": 0,
        "category_counts": {},
        "operations": [],
        "skipped": [],
        "failed": [],
        "log_file": str(active_log_file.resolve()),
    }

    target_path, error = validate_directory_path(str(target_dir))
    if target_path is None:
        log_activity(
            "FAILED",
            source=Path(str(target_dir)),
            message=f"Invalid directory - {error}",
            level="ERROR",
            logger=logger,
        )
        result["failed_count"] = 1
        result["failed"] = [{"path": str(target_dir), "error": error}]
        return result

    result["directory"] = str(target_path)
    log_activity(
        f"{mode_label}_START",
        source=target_path,
        message=f"Started {mode_label.lower()} operation",
        level="INFO",
        logger=logger,
    )

    try:
        eligible_files, skipped_items, scan_failures = scan_directory(
            target_path,
            log_file=active_log_file,
            extra_protected=extra_protected,
            skip_hidden=skip_hidden,
            logger=logger,
        )
    except (FileNotFoundError, PermissionError, OSError) as exc:
        err_msg = f"{type(exc).__name__}: {exc}"
        result["failed_count"] = 1
        result["failed"] = [{"path": str(target_path), "error": err_msg}]
        return result

    category_counts: Dict[str, int] = {}
    operations: List[Dict[str, str]] = []
    failed_items: List[Dict[str, str]] = list(scan_failures)
    reserved_by_category: Dict[str, Set[str]] = {}

    total_scanned = len(eligible_files) + len(skipped_items) + len(scan_failures)

    # Plan destination category for every eligible file
    planned_moves: List[Tuple[Path, str]] = [
        (file_path, get_file_category(file_path)) for file_path in eligible_files
    ]

    # Dynamically create only required category folders when NOT in dry-run mode
    needed_categories = {category for _, category in planned_moves}
    created_folders: Dict[str, Path] = {}
    folder_errors: Dict[str, str] = {}

    if not dry_run and needed_categories:
        for category in sorted(needed_categories):
            try:
                folder_map = create_category_folders(
                    target_path, [category], logger=logger
                )
                created_folders.update(folder_map)
            except (PermissionError, FileExistsError, OSError) as exc:
                folder_errors[category] = f"{type(exc).__name__}: {exc}"

    for file_path, category in planned_moves:
        category_dir = created_folders.get(category, target_path / category)
        reserved = reserved_by_category.setdefault(category, set())

        if not dry_run and category in folder_errors:
            err_msg = f"Category folder unavailable ({folder_errors[category]})"
            failed_items.append({"path": str(file_path), "error": err_msg})
            log_activity(
                "FAILED",
                source=file_path,
                destination=category_dir / file_path.name,
                message=err_msg,
                level="ERROR",
                logger=logger,
            )
            continue

        destination_path = generate_unique_filename(
            category_dir,
            file_path.name,
            reserved_names=reserved,
        )
        renamed = destination_path.name != file_path.name

        if dry_run:
            reserved.add(destination_path.name.lower())
            category_counts[category] = category_counts.get(category, 0) + 1
            operations.append(
                {
                    "status": "DRY-RUN",
                    "source": str(file_path),
                    "destination": str(destination_path),
                    "category": category,
                    "renamed": str(renamed),
                }
            )
            detail = (
                f"Would move to {category} (renamed duplicate)"
                if renamed
                else f"Would move to {category}"
            )
            log_activity(
                "DRY-RUN",
                source=file_path,
                destination=destination_path,
                message=detail,
                level="INFO",
                logger=logger,
            )
            continue

        # Actual safe file movement using shutil.move with explicit unique path
        try:
            if not file_path.exists():
                raise FileNotFoundError(f"Source file no longer exists: {file_path}")

            # Extra safety check so os.rename semantics inside shutil.move never overwrite
            if destination_path.exists():
                destination_path = generate_unique_filename(
                    category_dir,
                    file_path.name,
                )
                renamed = destination_path.name != file_path.name
                if destination_path.exists():
                    raise FileExistsError(
                        f"Destination already exists: {destination_path}"
                    )

            shutil.move(file_path, destination_path, copy_function=shutil.copy2)

            category_counts[category] = category_counts.get(category, 0) + 1
            operations.append(
                {
                    "status": "MOVED",
                    "source": str(file_path),
                    "destination": str(destination_path),
                    "category": category,
                    "renamed": str(renamed),
                }
            )
            detail = (
                f"Moved to {category} (renamed duplicate)"
                if renamed
                else f"Moved to {category}"
            )
            log_activity(
                "MOVED",
                source=file_path,
                destination=destination_path,
                message=detail,
                level="INFO",
                logger=logger,
            )

        except (
            FileNotFoundError,
            PermissionError,
            FileExistsError,
            shutil.SameFileError,
            shutil.SpecialFileError,
            shutil.Error,
            OSError,
        ) as exc:
            err_msg = f"{type(exc).__name__}: {exc}"
            failed_items.append({"path": str(file_path), "error": err_msg})
            log_activity(
                "FAILED",
                source=file_path,
                destination=destination_path,
                message=err_msg,
                level="ERROR",
                logger=logger,
            )
        except Exception as exc:  # Defensive catch so one file never halts the batch
            err_msg = f"Unexpected {type(exc).__name__}: {exc}"
            failed_items.append({"path": str(file_path), "error": err_msg})
            log_activity(
                "FAILED",
                source=file_path,
                destination=destination_path,
                message=err_msg,
                level="ERROR",
                logger=logger,
            )

    result["total_scanned"] = total_scanned
    result["organized_count"] = len(operations)
    result["skipped_count"] = len(skipped_items)
    result["failed_count"] = len(failed_items)
    result["category_counts"] = category_counts
    result["operations"] = operations
    result["skipped"] = skipped_items
    result["failed"] = failed_items

    log_activity(
        f"{mode_label}_END",
        source=target_path,
        message=(
            f"Scanned={total_scanned}, "
            f"{'Planned' if dry_run else 'Moved'}={len(operations)}, "
            f"Skipped={len(skipped_items)}, "
            f"Failed={len(failed_items)}"
        ),
        level="INFO",
        logger=logger,
    )
    return result


def display_preview(result: Dict[str, object]) -> None:
    """Display planned file movements from a dry-run result."""
    operations: List[Dict[str, str]] = result.get("operations", [])  # type: ignore[assignment]
    skipped: List[Dict[str, str]] = result.get("skipped", [])  # type: ignore[assignment]
    failed: List[Dict[str, str]] = result.get("failed", [])  # type: ignore[assignment]

    print()
    print("DRY-RUN PREVIEW (No files have been moved)")
    print(get_divider("-"))
    print(f"Directory: {result.get('directory', '')}")

    if not operations:
        print("No files eligible for organization.")
    else:
        for item in operations:
            src_name = Path(item["source"]).name
            dst_path = Path(item["destination"])
            category = item["category"]
            rename_note = " [renamed duplicate]" if item.get("renamed") == "True" else ""
            print(f"  {src_name}  ->  {category}/{dst_path.name}{rename_note}")

    if skipped:
        print(f"\nSkipped ({len(skipped)}):")
        for item in skipped:
            print(f"  {Path(item['path']).name}  ({item['reason']})")

    if failed:
        print(f"\nErrors ({len(failed)}):")
        for item in failed:
            print(f"  {Path(item['path']).name}  ({item['error']})")

    print(get_divider("-"))


def display_summary(result: Dict[str, object]) -> None:
    """Display a formatted execution summary report with dynamic counts."""
    divider = get_divider("-", max_width=32)
    is_dry_run = bool(result.get("dry_run", False))
    organized_label = "Planned to organize" if is_dry_run else "Successfully organized"
    header = (
        "AUTOMATED FILE ORGANIZER (DRY-RUN)"
        if is_dry_run
        else "AUTOMATED FILE ORGANIZER"
    )

    category_counts: Dict[str, int] = result.get("category_counts", {})  # type: ignore[assignment]

    print()
    print(header)
    print(divider)
    print(f"Total files scanned: {result.get('total_scanned', 0)}")
    print(f"{organized_label}: {result.get('organized_count', 0)}")
    print(f"Skipped files: {result.get('skipped_count', 0)}")
    print(f"Failed operations: {result.get('failed_count', 0)}")
    print(divider)
    print()

    printed_any = False
    for category in CATEGORY_ORDER:
        count = category_counts.get(category, 0)
        if count > 0:
            print(f"{category}: {count}")
            printed_any = True

    if not printed_any:
        print("No files categorized in this run.")

    failed: List[Dict[str, str]] = result.get("failed", [])  # type: ignore[assignment]
    if failed:
        print()
        print("Failure details:")
        for item in failed:
            print(f"  - {item['path']}: {item['error']}")

    print(f"\nLog file: {result.get('log_file', DEFAULT_LOG_FILE)}")


def confirm_action(prompt: str) -> bool:
    """Ask the user for explicit yes/no confirmation before moving files."""
    answer = input(f"{prompt} [y/N]: ").strip().lower()
    return answer in {"y", "yes"}


def print_welcome() -> None:
    """Print the console welcome banner."""
    border = get_divider("=")
    print(border)
    print("  AUTOMATED FILE ORGANIZER & CLEANUP UTILITY")
    print("  Datheon Python Programming Internship - Task 3")
    print(border)
    print("Organizes top-level files into Documents, Images, Videos, Audio,")
    print("Archives, Code, and Others without overwriting or deleting files.")
    print(border)


def main() -> None:
    """Run the interactive terminal menu loop."""
    setup_logger(DEFAULT_LOG_FILE)
    print_welcome()

    selected_dir: Optional[Path] = None
    last_summary: Optional[Dict[str, object]] = None

    try:
        while True:
            print()
            current_label = str(selected_dir) if selected_dir else "Not selected"
            print(f"Selected Directory: {current_label}")
            print(get_divider("-"))
            print("  1. Select directory")
            print("  2. Preview organization (Dry-run)")
            print("  3. Organize files")
            print("  4. View execution summary")
            print("  5. Exit")
            print()

            choice = input("Enter your choice (1-5): ").strip()

            if choice == "1":
                chosen = select_directory(default_dir=selected_dir)
                if chosen is not None:
                    selected_dir = chosen

            elif choice == "2":
                if selected_dir is None:
                    print("[INFO] Please select a directory first.")
                    selected_dir = select_directory()
                    if selected_dir is None:
                        continue

                preview_result = organize_files(selected_dir, dry_run=True)
                last_summary = preview_result
                display_preview(preview_result)
                display_summary(preview_result)

            elif choice == "3":
                if selected_dir is None:
                    print("[INFO] Please select a directory first.")
                    selected_dir = select_directory()
                    if selected_dir is None:
                        continue

                preview_result = organize_files(selected_dir, dry_run=True)
                display_preview(preview_result)

                planned_count = int(preview_result.get("organized_count", 0))
                if planned_count == 0:
                    print("[INFO] Nothing to move in this directory.")
                    last_summary = preview_result
                    continue

                if confirm_action(
                    f"Proceed with moving {planned_count} file(s) inside '{selected_dir}'?"
                ):
                    actual_result = organize_files(selected_dir, dry_run=False)
                    last_summary = actual_result
                    display_summary(actual_result)
                else:
                    print("[CANCELLED] Operation aborted. No files were moved.")

            elif choice == "4":
                if last_summary is None:
                    print("[INFO] No execution summary available yet. Run Preview or Organize first.")
                else:
                    display_summary(last_summary)

            elif choice == "5":
                print("\nThank you for using Automated File Organizer & Cleanup Utility. Goodbye!")
                break

            else:
                print("Invalid choice. Please enter a number from 1 to 5.")

    except (KeyboardInterrupt, EOFError):
        print("\n[EXIT] Session interrupted safely. No unexpected changes were made.")
        sys.exit(0)


if __name__ == "__main__":
    main()
