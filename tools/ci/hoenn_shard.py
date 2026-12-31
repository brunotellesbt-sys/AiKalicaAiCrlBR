"""Run a disjoint subset of unittest's discovered top-level Hoenn suites."""
import argparse
from pathlib import Path
import unittest


def select(suite, index, total):
    if not 0 <= index < total:
        raise ValueError(f"Invalid shard {index} of {total}")
    # Keep module/class fixtures together. Discovery is sorted by path and
    # includes import failures as tests. Do not filter by test name or duration.
    part = unittest.TestSuite(list(suite)[index::total])
    if not part.countTestCases():
        raise ValueError(f"No tests in shard {index} of {total}")
    return part


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=int)
    parser.add_argument("total", type=int)
    args = parser.parse_args()
    suite = unittest.TestLoader().discover(str(Path(__file__).resolve().parents[1] / "hoenn"))
    part = select(suite, args.index, args.total)
    print(f"Shard {args.index + 1}/{args.total}: {part.countTestCases()} of "
          f"{suite.countTestCases()} tests", flush=True)
    return int(not unittest.TextTestRunner(verbosity=2).run(part).wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
