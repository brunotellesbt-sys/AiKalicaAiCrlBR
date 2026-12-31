"""A automação de proteção não deve substituir regras nem aceitar um homônimo."""
from unittest import TestCase
from unittest.mock import patch

from require_check import ACTIONS, CHECK, RULE, ensure

UNPROTECTED = {"protection": {"enabled": False}}


def runs(app=ACTIONS, result="success"):
    return {"check_runs": [{"name": CHECK, "app": {"id": app}, "conclusion": result}]}


@patch("require_check.api")
class Protection(TestCase):
    def test_read_only(self, api):
        api.side_effect = [[], UNPROTECTED]
        self.assertFalse(ensure())
        self.assertEqual(api.call_count, 2)

    def test_active_is_unchanged(self, api):
        api.return_value = RULE["rules"]
        self.assertTrue(ensure(apply=True))
        api.assert_called_once_with("rules/branches/main")

    def test_only_add_after_success_then_verify(self, api):
        api.side_effect = [[], UNPROTECTED, runs(), [], {"id": 42}, RULE["rules"]]
        self.assertTrue(ensure(apply=True))
        writes = [c.args for c in api.call_args_list if len(c.args) > 1]
        self.assertEqual(writes, [("rulesets", RULE)])
        self.assertEqual(RULE["conditions"]["ref_name"], {"include": ["refs/heads/main"], "exclude": []})
        self.assertEqual(RULE["bypass_actors"], [])
        self.assertEqual(RULE["enforcement"], "active")

    def test_stop_before_write(self, api):
        for response in ([runs(123)], [runs(result="failure")], [runs(), [{"name": CHECK}]]):
            api.side_effect = [[], UNPROTECTED, *response]
            with self.assertRaises(RuntimeError):
                ensure(apply=True)
        self.assertTrue(all(len(c.args) == 1 for c in api.call_args_list))

    def test_permission_denied_or_unconfirmed(self, api):
        for response in ([RuntimeError("403")], [{"id": 42}, [], UNPROTECTED]):
            api.side_effect = [[], UNPROTECTED, runs(), [], *response]
            with self.assertRaises(RuntimeError):
                ensure(apply=True)
