import re
import unittest
from pathlib import Path

from version import __version__


class VersionTests(unittest.TestCase):
    def test_buildozer_reads_the_shared_version(self):
        project_dir = Path(__file__).parent
        spec = (project_dir / "buildozer.spec").read_text()
        version_match = re.search(
            r"version\.regex\s*=\s*(.+)", spec
        )
        filename_match = re.search(
            r"version\.filename\s*=\s*(.+)", spec
        )
        self.assertIsNotNone(version_match)
        self.assertIsNotNone(filename_match)

        pattern = version_match.group(1).strip()
        filename = filename_match.group(1).strip().replace(
            "%(source.dir)s", str(project_dir)
        )
        source = Path(filename).read_text()
        self.assertEqual(re.search(pattern, source).group(1), __version__)
        self.assertEqual(__version__, "2.0")


if __name__ == "__main__":
    unittest.main()
