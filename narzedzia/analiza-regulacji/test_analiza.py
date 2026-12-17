import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('analiza', Path(__file__).with_name('analiza.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class DaneTest(unittest.TestCase):
    def test_quality_and_simulation_are_not_real_measurements(self):
        row = {'a': [0, 0, 520], 'q': 0, 'sim': 0}
        self.assertEqual(mod.channel(row, 2), 52.0)
        self.assertIsNone(mod.channel({**row, 'q': 2 << 4}, 2))
        self.assertIsNone(mod.channel({**row, 'sim': 1 << 2}, 2))
        self.assertIsNone(mod.channel({'a': [0, 0, -1270], 'q': 0}, 2))

    def test_nested_json_and_chronological_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / 'data.json'
            f.write_text(json.dumps({'15': {'b': {'ts': 200, 'a': []}, 'a': {'ts': 100, 'a': []}}}))
            self.assertEqual([100, 200], [r['ts'] for r in mod.read_rows(f)])
            log = Path(tmp) / 'settings.txt'
            log.write_text('CZAS NIEZNANY BASELINE trybSerwa=1\n2026-12-02 16:04:20 ZMIANA pole=trybRegSerw wartosc=2\n', encoding='utf8')
            baseline, events = mod.read_log(log)
            self.assertEqual(baseline['trybSerwa'], '1')
            self.assertEqual(events[0][1:], ('trybRegSerw', '2'))


class DynamikaTest(unittest.TestCase):
    def test_recursive_replay_with_zero_model_stays_constant(self):
        import sys
        import numpy as np
        sys.path.insert(0, str(Path(__file__).parent))
        import dynamika
        rows = [{'temp': 52.0, 'ret': 40.0, 'chips': 70.0, 'k': 20, 'pump': 0} for _ in range(150)]
        model = (np.zeros(10), np.ones(10), np.zeros(11))
        result = dynamika.forecast(model, rows, 60, 60)
        self.assertEqual(len(result), 61)
        self.assertTrue(all(value == 52.0 for value in result))

    def test_features_do_not_use_future_observations(self):
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        import dynamika
        rows = [{'temp': 52.0, 'ret': 40.0, 'chips': 70.0, 'k': 20, 'pump': 0} for _ in range(150)]
        original = dynamika.features(rows, 60)
        rows[61] = {'temp': 90.0, 'ret': 90.0, 'chips': 90.0, 'k': 180, 'pump': 1}
        self.assertTrue((original == dynamika.features(rows, 60)).all())


class PompaTest(unittest.TestCase):
    def test_phase_features_use_only_observed_past(self):
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        import pompa
        rows = [{'temp': 52.0, 'ret': 40.0, 'chips': 70.0, 'k': 20, 'pump': 0} for _ in range(150)]
        for i in range(55, 61):
            rows[i]['pump'] = 1
        before = pompa.expanded(rows, 60)
        rows[61]['pump'] = 1
        self.assertTrue((before == pompa.expanded(rows, 60)).all())
        self.assertAlmostEqual(before[-2], 5 / 30)

    def test_rollout_zero_model_has_no_drift(self):
        import sys
        import numpy as np
        sys.path.insert(0, str(Path(__file__).parent))
        import pompa
        rows = [{'temp': 52.0, 'ret': 40.0, 'chips': 70.0, 'k': 20, 'pump': 0} for _ in range(150)]
        size = len(pompa.expanded(rows, 60))
        model = (np.zeros(size), np.ones(size), np.zeros(size + 1))
        self.assertEqual(pompa.rollout(model, pompa.expanded, rows, 60, 60), [52.0] * 61)


class TrendyTest(unittest.TestCase):
    def test_thresholds_and_no_future_data(self):
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        import trendy
        rows = [{'temp': 50.0, 'r': {'zd_tf': 50.0, 'zd_v': 0.0}} for _ in range(12)]
        rows[5] = {'temp': 50.8, 'r': {'zd_tf': 50.8, 'zd_v': 2.0}}
        result = trendy.signals(rows, 5, 52.0)
        self.assertTrue(result['raw_5min'])
        self.assertTrue(result['ema_5min'])
        self.assertFalse(result['central_30min'])
        rows[6] = {'temp': 95.0, 'r': {'zd_tf': 95.0, 'zd_v': 100.0}}
        self.assertEqual(result, trendy.signals(rows, 5, 52.0))

    def test_missing_diagnostics_does_not_create_a_signal(self):
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        import trendy
        rows = [{'temp': 50.0, 'r': {}} for _ in range(6)]
        self.assertIsNone(trendy.signals(rows, 5, 52.0))


if __name__ == '__main__':
    unittest.main()
