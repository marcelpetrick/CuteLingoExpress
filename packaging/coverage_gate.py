"""Enforce separate line and branch coverage minimums and write badge data.

Reads the JSON report produced by ``coverage json`` and fails when either the
line (statement) or the branch coverage ratio is below its threshold. With
``--badge-dir`` it also writes shields.io endpoint files for both metrics.
"""

import argparse
import json
import sys
from pathlib import Path

DEFAULT_MINIMUM = 99.0


def ratio(covered, total):
    """Return a percentage; an empty measurement counts as fully covered."""
    return 100.0 if total == 0 else covered * 100.0 / total


def measure(report):
    """Return line and branch coverage percentages from a coverage JSON report."""
    totals = report['totals']
    lines = ratio(totals['covered_lines'], totals['num_statements'])
    branches = ratio(totals['covered_branches'], totals['num_branches'])
    return lines, branches


def badge_color(percentage):
    """Pick a badge color that reflects the measured value."""
    if percentage >= 99.0:
        return 'brightgreen'
    if percentage >= 90.0:
        return 'yellow'
    return 'red'


def badge(label, percentage):
    """Build a shields.io endpoint document without rounding up to a pass."""
    shown = int(percentage * 100) / 100
    return {
        'schemaVersion': 1,
        'label': label,
        'message': f'{shown:.2f}%',
        'color': badge_color(percentage),
    }


def write_badges(directory, lines, branches):
    """Write line and branch coverage badge files into a directory."""
    directory.mkdir(parents=True, exist_ok=True)
    for name, label, value in (
        ('line-coverage.json', 'line coverage', lines),
        ('branch-coverage.json', 'branch coverage', branches),
    ):
        (directory / name).write_text(json.dumps(badge(label, value)) + '\n', encoding='utf-8')


def main(argv=None):
    """Check both coverage gates and return a process exit status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path, help='coverage JSON report')
    parser.add_argument('--min-line', type=float, default=DEFAULT_MINIMUM)
    parser.add_argument('--min-branch', type=float, default=DEFAULT_MINIMUM)
    parser.add_argument('--badge-dir', type=Path)
    arguments = parser.parse_args(argv)

    lines, branches = measure(json.loads(arguments.report.read_text(encoding='utf-8')))
    print(f'Line coverage: {lines:.2f}% (minimum {arguments.min_line:.2f}%)')
    print(f'Branch coverage: {branches:.2f}% (minimum {arguments.min_branch:.2f}%)')
    if arguments.badge_dir is not None:
        write_badges(arguments.badge_dir, lines, branches)

    failed = False
    if lines < arguments.min_line:
        print('Line coverage is below the minimum.', file=sys.stderr)
        failed = True
    if branches < arguments.min_branch:
        print('Branch coverage is below the minimum.', file=sys.stderr)
        failed = True
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
