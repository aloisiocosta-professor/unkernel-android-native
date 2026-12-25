import copy
import json
from pathlib import Path
import unittest

from scripts.harness.graph import PlanError, build_graph

ROOT = Path(__file__).resolve().parents[3]


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.index = json.loads((ROOT / 'docs/planning/issue-index.json').read_text())
        self.original = json.loads((ROOT / 'scripts/harness/dependencies.json').read_text())

    def test_real_plan_respects_every_dependency(self):
        graph = build_graph(self.index, self.original)
        order = graph['topological_order']
        for task in graph['tasks']:
            for dependency in task['dependencies']:
                self.assertLess(order.index(dependency), order.index(task['issue']))
        task6 = next(t for t in graph['tasks'] if t['issue'] == 6)
        self.assertIn(5, task6['dependencies'])
        self.assertFalse(graph['release_authorized'])
        self.assertFalse(graph['live_issue_states_verified'])
        self.assertTrue(all(t['acceptance'] == 'not_verified' for t in graph['tasks']))

    def test_cycle_inside_release_is_rejected(self):
        self.original['1'] = [11]
        with self.assertRaisesRegex(PlanError, 'cycle'):
            build_graph(self.index, self.original)

    def test_unknown_task_dependency_is_rejected(self):
        self.index['tasks'][0]['depends'] = ['missing-key']
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_unknown_numeric_dependency_is_rejected(self):
        self.original['1'] = [99999]
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_duplicate_task_ownership_is_rejected(self):
        self.index['phases'][1]['children'].append(copy.deepcopy(self.index['phases'][0]['children'][0]))
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_task_without_definition_is_rejected(self):
        self.index['tasks'].pop()
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_task_declared_in_wrong_version_is_rejected(self):
        self.index['tasks'][0]['version'] = '0.2.0'
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_future_phase_dependency_is_rejected(self):
        self.index['phases'][0]['depends'] = ['1.0.0']
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_persistent_validation_cannot_precede_disk(self):
        self.original['1'] = [5]
        with self.assertRaisesRegex(PlanError, 'future release'):
            build_graph(self.index, self.original)

    def test_empty_plan_or_missing_original_metadata_is_rejected(self):
        for original in ({}, {'1': []}):
            with self.subTest(original=original), self.assertRaises(PlanError):
                build_graph(self.index, original)
        self.index['phases'] = []
        with self.assertRaises(PlanError):
            build_graph(self.index, self.original)

    def test_empty_requirements_or_unknown_source_is_rejected(self):
        for field, value in [('features', []), ('tests', []), ('source', 'file:///tmp/input')]:
            index = copy.deepcopy(self.index)
            index['tasks'][0][field] = value
            with self.subTest(field=field), self.assertRaises(PlanError):
                build_graph(index, self.original)

    def test_root_collision_or_boolean_issue_is_rejected(self):
        for value in (True, 0, self.index['root']['number']):
            index = copy.deepcopy(self.index)
            index['phases'][0]['children'][0]['number'] = value
            with self.subTest(value=value), self.assertRaises(PlanError):
                build_graph(index, self.original)

    def test_phase_prerequisites_are_expanded_to_tasks(self):
        graph = build_graph(self.index, self.original)
        task2 = next(t for t in graph['tasks'] if t['issue'] == 2)
        previous = {c['number'] for c in self.index['phases'][0]['children']}
        self.assertTrue(previous.issubset(task2['dependencies']))
