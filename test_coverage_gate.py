"""Tests for the separate line and branch coverage gate used by the pipeline."""

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

GATE_PATH = Path(__file__).resolve().parent / 'packaging' / 'coverage_gate.py'
SPEC = importlib.util.spec_from_file_location('coverage_gate', GATE_PATH)
coverage_gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(coverage_gate)


def report(lines, statements, branches, branch_total):
    """Build the subset of a coverage JSON report that the gate reads."""
    return {'totals': {
        'covered_lines': lines, 'num_statements': statements,
        'covered_branches': branches, 'num_branches': branch_total,
    }}


class CoverageGateTests(unittest.TestCase):
    """Both metrics are gated independently and badges show measured values."""

    def run_gate(self, data, *arguments):
        """Run the gate on a temporary report and return status and output."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'coverage.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            badges = Path(directory) / 'badges'
            stdout, stderr = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                status = coverage_gate.main([str(path), '--badge-dir', str(badges), *arguments])
            files = {name.name: json.loads(name.read_text(encoding='utf-8'))
                     for name in badges.iterdir()}
        return status, stdout.getvalue(), stderr.getvalue(), files

    def test_passing_report_writes_both_badges(self):
        """Values at or above both minimums pass and are published unrounded."""
        status, stdout, stderr, files = self.run_gate(report(999, 1000, 199, 200))
        self.assertEqual(status, 0)
        self.assertEqual(stderr, '')
        self.assertIn('Line coverage: 99.90%', stdout)
        self.assertEqual(files['line-coverage.json']['message'], '99.90%')
        self.assertEqual(files['branch-coverage.json']['message'], '99.50%')
        self.assertEqual(files['branch-coverage.json']['label'], 'branch coverage')
        self.assertEqual(files['line-coverage.json']['color'], 'brightgreen')

    def test_branch_shortfall_fails_even_when_lines_pass(self):
        """A good line ratio cannot compensate for missing branches."""
        status, _, stderr, files = self.run_gate(report(100, 100, 98, 100))
        self.assertEqual(status, 1)
        self.assertIn('Branch coverage is below', stderr)
        self.assertNotIn('Line coverage is below', stderr)
        self.assertEqual(files['branch-coverage.json']['color'], 'yellow')

    def test_line_shortfall_fails_even_when_branches_pass(self):
        """A good branch ratio cannot compensate for missing lines."""
        status, _, stderr, files = self.run_gate(report(80, 100, 10, 10))
        self.assertEqual(status, 1)
        self.assertIn('Line coverage is below', stderr)
        self.assertNotIn('Branch coverage is below', stderr)
        self.assertEqual(files['line-coverage.json']['color'], 'red')

    def test_badge_never_rounds_up_to_threshold(self):
        """98.999% must not be displayed as 99.00%."""
        self.assertEqual(coverage_gate.badge('x', 98.999)['message'], '98.99%')
        self.assertEqual(coverage_gate.badge_color(98.999), 'yellow')

    def test_custom_minimums_and_empty_measurements(self):
        """Thresholds are configurable and an empty branch set counts as covered."""
        status, stdout, _, _ = self.run_gate(report(90, 100, 0, 0), '--min-line', '90')
        self.assertEqual(status, 0)
        self.assertIn('Branch coverage: 100.00%', stdout)

    def test_gate_without_badge_directory(self):
        """Badge output is optional."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'coverage.json'
            path.write_text(json.dumps(report(1, 1, 1, 1)), encoding='utf-8')
            with redirect_stdout(io.StringIO()):
                self.assertEqual(coverage_gate.main([str(path)]), 0)
            self.assertEqual(sorted(item.name for item in Path(directory).iterdir()),
                             ['coverage.json'])


if __name__ == '__main__':
    unittest.main()
