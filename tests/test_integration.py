import threading
import unittest
import urllib.request
import urllib.error
from http.server import HTTPServer
from api_server import Handler
from integration import run
from integration import post

PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"


class TestIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", PORT), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_full_pipeline(self):
        res = run(count=20, seed=42, bins=5, base_url=BASE)
        self.assertEqual(len(res["values"]), 20)
        self.assertIn("mean", res["statistics"])
        self.assertIn("median", res["statistics"])
        self.assertEqual(len(res["histogram"]), 5)

    def test_generate_error(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            run(count=0, seed=42, base_url=BASE)
        self.assertEqual(ctx.exception.code, 400)

    def test_stats_empty_error(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            post("/stats", {"values": []}, base_url=BASE)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
