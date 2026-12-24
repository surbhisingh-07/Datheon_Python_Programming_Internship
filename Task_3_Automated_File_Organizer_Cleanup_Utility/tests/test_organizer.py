"""Unit tests for the Automated File Organizer & Cleanup Utility.

All tests execute inside isolated temporary directories created with
tempfile.TemporaryDirectory so the user's real files (e.g., Downloads) are
never touched.
"""

from __future__ import annotations

import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

# Allow importing organizer.py from the repository root folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import organizer  # noqa: E402


class TestFileOrganizer(unittest.TestCase):
    """Comprehensive test suite for organizer.py."""

    def setUp(self) -> None:
        self.temp_dir_obj = tempfile.TemporaryDirectory()
        self.log_dir_obj = tempfile.TemporaryDirectory()
        self.test_dir = Path(self.temp_dir_obj.name)
        self.log_file = Path(self.log_dir_obj.name) / "organizer.log"

    def tearDown(self) -> None:
        # Close any open FileHandler pointing to the temp log before cleanup
        logger = organizer.logging.getLogger(organizer.LOGGER_NAME)
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()
        self.temp_dir_obj.cleanup()
        self.log_dir_obj.cleanup()

    def _create_file(self, relative_path: str, content: str = "sample") -> Path:
        path = self.test_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_get_file_category_all_groups(self) -> None:
        cases = {
            "report.pdf": "Documents",
            "slides.PPTX": "Documents",
            "data.csv": "Documents",
            "photo.jpg": "Images",
            "logo.SVG": "Images",
            "clip.mp4": "Videos",
            "movie.mkv": "Videos",
            "song.mp3": "Audio",
            "track.flac": "Audio",
            "backup.zip": "Archives",
            "bundle.tar.gz": "Archives",
            "script.py": "Code",
            "query.SQL": "Code",
            "notes.unknownext": "Others",
            "README_NO_EXT": "Others",
        }
        for filename, expected_category in cases.items():
            with self.subTest(filename=filename):
                self.assertEqual(organizer.get_file_category(filename), expected_category)

    def test_organize_all_core_categories(self) -> None:
        self._create_file("report.pdf", "pdf-data")
        self._create_file("photo.JPG", "img-data")
        self._create_file("movie.mp4", "vid-data")
        self._create_file("song.mp3", "aud-data")
        self._create_file("archive.zip", "zip-data")
        self._create_file("app.py", "print('hi')")
        self._create_file("mystery.xyz", "other-data")

        result = organizer.organize_files(
            self.test_dir,
            dry_run=False,
            log_file=self.log_file,
        )

        self.assertEqual(result["organized_count"], 7)
        self.assertEqual(result["failed_count"], 0)
        self.assertEqual(result["category_counts"]["Documents"], 1)
        self.assertEqual(result["category_counts"]["Images"], 1)
        self.assertEqual(result["category_counts"]["Videos"], 1)
        self.assertEqual(result["category_counts"]["Audio"], 1)
        self.assertEqual(result["category_counts"]["Archives"], 1)
        self.assertEqual(result["category_counts"]["Code"], 1)
        self.assertEqual(result["category_counts"]["Others"], 1)

        self.assertTrue((self.test_dir / "Documents" / "report.pdf").exists())
        self.assertTrue((self.test_dir / "Images" / "photo.JPG").exists())
        self.assertTrue((self.test_dir / "Videos" / "movie.mp4").exists())
        self.assertTrue((self.test_dir / "Audio" / "song.mp3").exists())
        self.assertTrue((self.test_dir / "Archives" / "archive.zip").exists())
        self.assertTrue((self.test_dir / "Code" / "app.py").exists())
        self.assertTrue((self.test_dir / "Others" / "mystery.xyz").exists())

    def test_duplicate_filename_renaming_preserves_all_files(self) -> None:
        existing_1 = self._create_file("Documents/report.pdf", "version-0")
        existing_2 = self._create_file("Documents/report_1.pdf", "version-1")
        incoming = self._create_file("report.pdf", "version-2")

        # Also verify compound suffix preservation
        self._create_file("Archives/data.tar.gz", "old-tar")
        self._create_file("data.tar.gz", "new-tar")

        result = organizer.organize_files(
            self.test_dir,
            dry_run=False,
            log_file=self.log_file,
        )

        self.assertEqual(result["organized_count"], 2)
        self.assertEqual(result["failed_count"], 0)

        renamed_pdf = self.test_dir / "Documents" / "report_2.pdf"
        renamed_tar = self.test_dir / "Archives" / "data_1.tar.gz"

        self.assertFalse(incoming.exists())
        self.assertEqual(existing_1.read_text(encoding="utf-8"), "version-0")
        self.assertEqual(existing_2.read_text(encoding="utf-8"), "version-1")
        self.assertEqual(renamed_pdf.read_text(encoding="utf-8"), "version-2")
        self.assertEqual(
            (self.test_dir / "Archives" / "data.tar.gz").read_text(encoding="utf-8"),
            "old-tar",
        )
        self.assertEqual(renamed_tar.read_text(encoding="utf-8"), "new-tar")

    def test_empty_directory_creates_no_folders(self) -> None:
        result = organizer.organize_files(
            self.test_dir,
            dry_run=False,
            log_file=self.log_file,
        )

        self.assertEqual(result["total_scanned"], 0)
        self.assertEqual(result["organized_count"], 0)
        self.assertEqual(result["failed_count"], 0)

        subdirs = [p for p in self.test_dir.iterdir() if p.is_dir()]
        self.assertEqual(subdirs, [])

    def test_invalid_directory_paths(self) -> None:
        missing = self.test_dir / "does_not_exist"
        file_path = self._create_file("not_a_dir.txt", "hello")

        res_missing = organizer.organize_files(
            missing, dry_run=False, log_file=self.log_file
        )
        self.assertEqual(res_missing["failed_count"], 1)

        path_obj, err = organizer.validate_directory_path(str(file_path))
        self.assertIsNone(path_obj)
        self.assertIn("not a directory", err.lower())

        path_empty, err_empty = organizer.validate_directory_path("   ")
        self.assertIsNone(path_empty)
        self.assertTrue(len(err_empty) > 0)

    def test_dry_run_makes_no_filesystem_changes(self) -> None:
        src_doc = self._create_file("report.pdf", "new-content")
        self._create_file("Documents/report.pdf", "existing-content")
        src_img = self._create_file("banner.png", "png-content")

        result = organizer.organize_files(
            self.test_dir,
            dry_run=True,
            log_file=self.log_file,
        )

        self.assertTrue(result["dry_run"])
        self.assertEqual(result["organized_count"], 2)
        self.assertTrue(src_doc.exists())
        self.assertTrue(src_img.exists())
        # Images folder must NOT have been created during dry-run
        self.assertFalse((self.test_dir / "Images").exists())

        destinations = [Path(op["destination"]).name for op in result["operations"]]
        self.assertIn("report_1.pdf", destinations)
        self.assertIn("banner.png", destinations)

    def test_permission_error_continues_other_files_and_logs(self) -> None:
        locked_file = self._create_file("locked.pdf", "locked-data")
        ok_file = self._create_file("photo.png", "ok-data")

        real_move = shutil.move

        def selective_move(src, dst, copy_function=shutil.copy2):
            if Path(src).resolve() == locked_file.resolve():
                raise PermissionError("Simulated access denied")
            return real_move(src, dst, copy_function=copy_function)

        with patch("organizer.shutil.move", side_effect=selective_move):
            result = organizer.organize_files(
                self.test_dir,
                dry_run=False,
                log_file=self.log_file,
            )

        self.assertEqual(result["organized_count"], 1)
        self.assertEqual(result["failed_count"], 1)
        self.assertTrue(locked_file.exists())
        self.assertFalse(ok_file.exists())
        self.assertTrue((self.test_dir / "Images" / "photo.png").exists())

        log_text = self.log_file.read_text(encoding="utf-8")
        self.assertIn("ACTION=MOVED", log_text)
        self.assertIn("ACTION=FAILED", log_text)
        self.assertIn("PermissionError", log_text)

    def test_ignores_subdirectories_hidden_and_log_files(self) -> None:
        nested_file = self._create_file("Documents/already_sorted.pdf", "keep-here")
        hidden_file = self._create_file(".hidden_secret", "keep-hidden")
        self._create_file("notes.txt", "move-me")
        # Ensure a log file inside target_dir is also skipped safely
        local_log = self._create_file("organizer.log", "existing log\n")

        result = organizer.organize_files(
            self.test_dir,
            dry_run=False,
            log_file=self.log_file,
        )

        self.assertEqual(result["organized_count"], 1)
        self.assertEqual(result["skipped_count"], 2)  # .hidden_secret and organizer.log
        self.assertTrue(nested_file.exists())
        self.assertTrue(hidden_file.exists())
        self.assertTrue(local_log.exists())
        self.assertTrue((self.test_dir / "Documents" / "notes.txt").exists())

    def test_display_summary_output_format(self) -> None:
        self._create_file("doc.pdf", "a")
        self._create_file("pic.png", "b")
        result = organizer.organize_files(
            self.test_dir, dry_run=False, log_file=self.log_file
        )

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            organizer.display_summary(result)

        output = buffer.getvalue()
        self.assertIn("AUTOMATED FILE ORGANIZER", output)
        self.assertIn("Total files scanned: 2", output)
        self.assertIn("Successfully organized: 2", output)
        self.assertIn("Skipped files: 0", output)
        self.assertIn("Failed operations: 0", output)
        self.assertIn("Documents: 1", output)
        self.assertIn("Images: 1", output)

    def test_select_directory_manual_path(self) -> None:
        with patch("builtins.input", side_effect=["2", str(self.test_dir)]):
            with redirect_stdout(io.StringIO()):
                chosen = organizer.select_directory()
        self.assertEqual(chosen, self.test_dir.resolve())


if __name__ == "__main__":
    unittest.main()
