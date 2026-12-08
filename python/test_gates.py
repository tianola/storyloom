"""The gate registry is complete and honest: every stage-contract gate is registered,
every registered gate is well-formed, and every added gate names the test that proves it.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from workflow import gates  # noqa: E402
from workflow import stage_contract as SC  # noqa: E402


class RegistryCompleteness(unittest.TestCase):
    def test_the_registry_validates_itself(self):
        self.assertEqual(gates.validate(), [])

    def test_every_stage_contract_gate_is_registered(self):
        missing = [g for stage in SC.STAGES for g in SC.contract(stage)["gates"]
                   if g not in gates.GATES]
        self.assertEqual(missing, [])

    def test_every_added_gate_names_the_test_that_proves_it(self):
        unproven = [g for g, e in gates.GATES.items()
                    if e["status"] == "added" and not e.get("proven_by")]
        self.assertEqual(unproven, [],
                         "a gate with no failing test is not a gate; add the test or drop the gate")

    def test_the_new_gates_are_registered_with_their_severity(self):
        self.assertEqual(gates.gate("master_stale")["severity"], "error")
        self.assertEqual(gates.gate("manifest_missing")["severity"], "error")
        self.assertEqual(gates.gate("stale-output")["severity"], "error")
        self.assertEqual(gates.gate("shot-coverage")["status"], "changed")
        self.assertEqual(gates.gate("model-routing")["status"], "changed")

    def test_an_unknown_gate_is_refused_not_returned_empty(self):
        with self.assertRaises(KeyError):
            gates.gate("no-such-gate")


if __name__ == "__main__":
    unittest.main()
