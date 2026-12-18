import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from delivery_route.core import route, demo_result
from delivery_route.web import PAGE
from delivery_route.cli import chart_svg
ROOT = os.path.join(os.path.dirname(__file__), "..")
class CoreTest(unittest.TestCase):
    def setUp(self): self.r = demo_result()
    def test_rows_present(self): self.assertGreaterEqual(len(self.r["rows"]), 3)
    def test_summary_keys(self):
        for k, *_ in [('stops', 'Stops', 'Paradas', 'Paradas'), ('total_km', 'Total km', 'Km totais', 'Km totales'), ('finish_clock', 'Finish clock', 'Horário de término', 'Hora de fin'), ('late_stops', 'Late stops', 'Paradas atrasadas', 'Paradas retrasadas'), ('waiting_minutes', 'Waiting minutes', 'Minutos de espera', 'Minutos de espera'), ('service_minutes', 'Service minutes', 'Minutos de atendimento', 'Minutos de servicio')]: self.assertIn(k, self.r["summary"])
    def test_notes_present(self): self.assertTrue(self.r["notes"])
    def test_deterministic(self): self.assertEqual(demo_result(), self.r)
    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(self.r), chart_svg(demo_result()))
        self.assertIn("<svg", chart_svg(self.r))

    def test_all_stops_once(self):
        labels = [r["label"] for r in self.r["rows"]]
        self.assertEqual(len(labels), len(set(labels)))
    def test_clock_format(self):
        self.assertRegex(self.r["summary"]["finish_clock"], r"^\d{2}:\d{2}$")
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): route({"stops": []})
    def test_late_flagged(self):
        r = route({"depot": {"x": 0, "y": 0}, "speed_kmh": 10, "start_minute": 600,
                   "stops": [{"label": "Far", "x": 30, "y": 0, "window_start": 480, "window_end": 540, "service_minutes": 5}]})
        self.assertEqual(r["summary"]["late_stops"], 1)
        self.assertIn("LATE", r["rows"][0]["detail"])

class I18nTest(unittest.TestCase):
    def test_three_dictionaries_same_keys(self):
        m = re.search(r"const I18N=(\{.*?\});", PAGE, re.S)
        self.assertIsNotNone(m); d = json.loads(m.group(1))
        self.assertEqual(set(d), {"en", "pt", "es"})
        self.assertEqual(set(d["en"]), set(d["pt"])); self.assertEqual(set(d["en"]), set(d["es"]))
    def test_selector_and_storage(self):
        for token in ['data-lang="en"', 'data-lang="pt"', 'data-lang="es"', "localStorage", "ara1854-lang"]:
            self.assertIn(token, PAGE)
    def test_readmes_exist_and_link(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh: text = fh.read()
            for other in ["README.md", "README.pt-BR.md", "README.es.md"]:
                self.assertIn(other, text)
if __name__ == "__main__": unittest.main()
