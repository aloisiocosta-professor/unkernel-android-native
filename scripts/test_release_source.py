import unittest
from check_release_source import REQUIRED, validate


class ReleaseSourceTests(unittest.TestCase):
    def branch(self):
        return {
            'name': 'main', 'protected': True, 'commit': {'sha': 'expected'},
            'protection': {'required_status_checks': {
                'enforcement_level': 'everyone', 'contexts': sorted(REQUIRED),
            }},
        }

    def test_complete_policy_is_accepted(self):
        validate(self.branch(), 'expected')

    def test_protected_flag_alone_is_insufficient(self):
        branch = self.branch()
        branch['protection']['required_status_checks']['contexts'] = []
        with self.assertRaises(ValueError):
            validate(branch, 'expected')

    def test_main_advance_rejects_stale_release(self):
        with self.assertRaises(ValueError):
            validate(self.branch(), 'older-commit')

    def test_admin_exemption_is_rejected(self):
        branch = self.branch()
        branch['protection']['required_status_checks']['enforcement_level'] = 'non_admins'
        with self.assertRaises(ValueError):
            validate(branch, 'expected')

    def test_other_protected_branch_is_rejected(self):
        branch = self.branch()
        branch['name'] = 'develop'
        with self.assertRaises(ValueError):
            validate(branch, 'expected')
