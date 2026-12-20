import unittest

from narzedzia.eksport_telemetria_nastawy import combine


class CombinedExportTests(unittest.TestCase):
    def setUp(self):
        self.firebase = {
            "piec": {
                "telemetry": {
                    "1m": {"v1": {"2026": {"12": {"01": {
                        "r1": {"ts": 100, "seq": 1, "a": [1, 2], "k": 0, "s": 0},
                        "r2": {"ts": 101, "seq": 2, "a": [3, 4], "k": 0, "s": 0},
                    }}}}}
                },
                "ustawienia_log": {
                    "2026-12-01": {
                        "boot": {"event_id": "boot", "boot_id": "B", "seq": 1,
                                 "ts": 100, "kind": "snapshot", "config": {"piKp": 80}},
                        "e2": {"event_id": "e2", "boot_id": "B", "seq": 2,
                               "ts": 100, "kind": "change", "pole": "piKp", "poprzednia": 80, "wartosc": 90},
                        "e3": {"event_id": "e3", "boot_id": "B", "seq": 3,
                               "ts": 100, "kind": "change", "pole": "piKp", "poprzednia": 90, "wartosc": 100},
                    }
                },
            }
        }

    def test_snapshot_and_same_second_changes_joined_in_sequence(self):
        out = combine(self.firebase)
        self.assertEqual(out["telemetry_count"], 2)
        self.assertEqual(out["settings_event_count"], 3)
        self.assertTrue(out["settings_baseline_present"])
        self.assertEqual(out["telemetry"][0]["settings_at_sample"], {"piKp": 100})
        self.assertTrue(out["telemetry"][0]["settings_baseline_known"])

    def test_range_filters_samples_but_keeps_state_events_before_range(self):
        out = combine(self.firebase, from_ts=101, to_ts=101)
        self.assertEqual(out["telemetry_count"], 1)
        self.assertEqual(out["telemetry"][0]["settings_at_sample"], {"piKp": 100})
        self.assertEqual([e["event_id"] for e in out["setting_events"]], ["boot", "e2", "e3"])

    def test_missing_baseline_is_explicit(self):
        data = {"piec": {"telemetry": self.firebase["piec"]["telemetry"],
                         "ustawienia_log": {"2026-12-01": {
                             "e": {"event_id": "e", "ts": 100, "pole": "piKp", "wartosc": 90}
                         }}}}
        out = combine(data)
        self.assertFalse(out["settings_baseline_present"])
        self.assertFalse(out["telemetry"][0]["settings_baseline_known"])
        self.assertEqual(out["telemetry"][0]["settings_at_sample"], {"piKp": 90})

    def test_telemetry_only_export_is_supported(self):
        tree = self.firebase["piec"]["telemetry"]["1m"]["v1"]
        out = combine(tree)
        self.assertEqual(out["telemetry_count"], 2)
        self.assertEqual(out["settings_event_count"], 0)
        self.assertIsNone(out["telemetry"][0]["settings_at_sample"])

    def test_separate_settings_log_branch_export_is_supported(self):
        telemetry = self.firebase["piec"]["telemetry"]["1m"]["v1"]
        settings_branch = self.firebase["piec"]["ustawienia_log"]
        out = combine(telemetry, settings_branch)
        self.assertEqual(out["settings_event_count"], 3)
        self.assertEqual(out["telemetry"][0]["settings_at_sample"], {"piKp": 100})


if __name__ == "__main__":
    unittest.main()
