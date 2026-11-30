"""PROVIDED platform tests: read-only guard and evidence store. These must pass before and after the lab."""
import unittest
from sre_lab.evidence import EvidenceStore
from sre_lab.guard import ActionGuard, ReadOnlyViolation
from sre_lab.models import EvidenceRef


class GuardTests(unittest.TestCase):
    def test_reads_are_allowed_and_audited(self):
        g = ActionGuard()
        EvidenceStore("INC-4821", guard=g).get_alert(actor="t")
        self.assertEqual(g.events[-1]["type"], "read")

    def test_any_write_is_blocked_and_audited(self):
        g = ActionGuard()
        for action in ("restart_database", "rollback_release", "scale_deployment", "update_config", "kubectl_apply"):
            with self.assertRaises(ReadOnlyViolation):
                g.execute(action, target="reservations-db-primary", actor="database")
        self.assertTrue(all(e["type"] == "BLOCKED" for e in g.events))

    def test_store_returns_copies(self):
        s = EvidenceStore("INC-4821")
        s.get_alert(actor="t")["service"] = "tampered"
        self.assertEqual(s.get_alert(actor="t")["service"], "reservations-api")


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.s = EvidenceStore("INC-4821")

    def test_valid_ref_verifies(self):
        self.assertTrue(self.s.verify(EvidenceRef("db_stats", "pool", '"peak_in_use": 30')))
        self.assertTrue(self.s.verify(EvidenceRef("metrics", "error_rate_pct@2026-11-12T14:05:00Z", '"value": 6.2')))

    def test_fabricated_ref_fails(self):
        self.assertFalse(self.s.verify(EvidenceRef("db_stats", "Q9", "Seq Scan")))
        self.assertFalse(self.s.verify(EvidenceRef("deploys", "D1", "v9.9.9")))


if __name__ == "__main__":
    unittest.main()
