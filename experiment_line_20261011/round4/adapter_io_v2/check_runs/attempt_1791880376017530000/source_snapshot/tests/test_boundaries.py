"""Source-bound tests for the changed boundary; no learner import/execution."""
import ast
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / 'adapter'


class SourceBoundaryTests(unittest.TestCase):
    def test_numerical_cost_fixture_sources_identical(self):
        expected = {
            'numerics.py': '1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512',
            'costs.py': '9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3',
            'synthetic.py': '074cea10cce356ed6e724b84421bd0955c214ec47bdfef005af5614ed013f962',
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest)

    def test_engine_only_guard_task_and_bindings_changed(self):
        old = (OLD / 'engine.py').read_text()
        expected = old.replace("'durability.py', 'synthetic.py'", "'durability.py', 'synthetic.py', 'object_pool.py', 'io_bounds.py'")
        expected = expected.replace('R04-E03-synthetic-only', 'R04-E04-synthetic-only')
        expected = expected.replace("        while epoch < 120:\n            self.journal.guard()", "        while epoch < 120:\n            # Each branch below reaches Journal.call before its numerical callback.\n            # Strict fresh-byte validation remains at that public entry.")
        self.assertEqual((ROOT / 'engine.py').read_text(), expected)
        tree = ast.parse(expected)
        fitter = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Fitter')
        methods = {node.name: node for node in fitter.body if isinstance(node, ast.FunctionDef)}
        for name, category in [('candidate_event', 'opportunity_decision'), ('screened_event', 'screened_decision'), ('stream', 'epoch_stream')]:
            direct = [n for n in ast.walk(methods[name]) if isinstance(n, ast.Call)
                      and isinstance(n.func, ast.Attribute) and n.func.attr == 'simple']
            self.assertTrue(any(n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == category for n in direct))
        self.assertIn('self.journal.call', ast.unparse(methods['call']))

    def test_specs_precede_checks_and_no_full_suite_discovery(self):
        for name in ('BYTE_FORMAT.md', 'INTEGRITY_BOUNDARY.md', 'RESOURCE_ADMISSION.md', 'TEST_PLAN.md'):
            self.assertTrue((ROOT / name).is_file())
        tree = ast.parse((ROOT / 'run_checks.py').read_text())
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'PATTERNS' for t in node.targets):
                patterns = ast.literal_eval(node.value)
                self.assertNotIn('test_engine.py', patterns)
                self.assertNotIn('test_*.py', patterns)
                self.assertIn('test_tracebench.py', patterns)
                break
        else:
            self.fail('No explicit isolated test patterns')


if __name__ == '__main__':
    unittest.main()
