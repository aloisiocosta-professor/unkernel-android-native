"""Unit-test command that treats skips/expected failures as an incomplete run."""
from pathlib import Path
import sys
import unittest


def complete_success(result):
    return (result.testsRun > 0 and result.wasSuccessful()
            and not result.skipped and not result.expectedFailures)


def main():
    root = Path(__file__).resolve().parents[2]
    suite = unittest.defaultTestLoader.discover(str(root / 'scripts/harness/tests'))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if complete_success(result) else 1


if __name__ == '__main__':
    sys.exit(main())
