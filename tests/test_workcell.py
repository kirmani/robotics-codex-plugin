import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / "plugins/robotics/skills/robot-workcell/scripts/workcell.py"


class AdapterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        process = subprocess.Popen(
            [sys.executable, str(ROOT / "examples/linear-stage/controller.py"), "--port", "0"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        cls.addClassCleanup(process.stdout.close)
        cls.addClassCleanup(process.wait, 5)
        cls.addClassCleanup(process.terminate)
        cls.url = process.stdout.readline().strip().split()[-1]
        cls.profile = Path(cls.temp.name) / "robotics-workcell.json"
        cls.profile.write_text(json.dumps({"version": 1, "url": cls.url}))

    def client(self, *args):
        return subprocess.run([sys.executable, str(CLIENT), "--profile", str(self.profile), *args],
                              text=True, capture_output=True, timeout=5)

    def test_discover_move_and_read(self):
        catalog = self.client("describe", "--environment", "virtual")
        self.assertEqual(catalog.returncode, 0, catalog.stderr)
        self.assertEqual({t["name"] for t in json.loads(catalog.stdout)["tools"]}, {"move_to", "read_position"})
        result = self.client("call", "move_to", "--environment", "virtual", "--args", '{"position_mm":35.5}')
        self.assertEqual(result.returncode, 0, result.stderr)
        readback = self.client("call", "read_position", "--environment", "virtual")
        self.assertEqual(json.loads(readback.stdout)["position_mm"], 35.5)

    def test_invalid_commands_preserve_state(self):
        read = ("call", "read_position", "--environment", "virtual")
        before = self.client(*read).stdout
        for args in [('{"position_mm":120}', "virtual"), ('{"position_mm":true}', "virtual"),
                     ('{"position_mm":3}', "physical"), ("[]", "virtual")]:
            with self.subTest(args=args):
                self.assertNotEqual(self.client("call", "move_to", "--args", args[0],
                                                "--environment", args[1]).returncode, 0)
        self.assertEqual(self.client(*read).stdout, before)
        self.assertNotEqual(self.client("call", "move_to").returncode, 0)

    def test_raw_request_must_select_environment(self):
        req = Request(self.url + "/tool", headers={"Content-Type": "application/json"},
                      data=b'{"name":"move_to","arguments":{"position_mm":10}}')
        with self.assertRaises(HTTPError) as error:
            urlopen(req, timeout=3)
        self.assertEqual(error.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
