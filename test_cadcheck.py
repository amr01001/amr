import tempfile
import unittest
from pathlib import Path

import ezdxf
from cadcheck import inspect, main


class CadCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "drawing.dxf"

    def drawing(self, units=5):
        doc = ezdxf.new("R2010")
        doc.header["$INSUNITS"] = units
        doc.layers.new("A-WALL")
        return doc

    def test_clean_drawing_unchanged(self):
        doc = self.drawing()
        doc.modelspace().add_line((0, 0), (100, 0), dxfattribs={"layer": "A-WALL"})
        doc.saveas(self.path)
        before = self.path.read_bytes()
        result = inspect(self.path)
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["layer_counts"], {"A-WALL": 1})
        self.assertEqual(before, self.path.read_bytes())

    def test_units_and_degenerate_line(self):
        doc = self.drawing(4)
        doc.modelspace().add_line((0, 0), (0, 0))
        doc.saveas(self.path)
        self.assertEqual({i["code"] for i in inspect(self.path)["issues"]},
                         {"units_mismatch", "short_line"})

    def test_invalid_tolerance(self):
        with self.assertRaises(ValueError):
            inspect(self.path, tolerance=float("nan"))

    def test_unsupported_extension(self):
        with self.assertRaises(SystemExit) as ctx:
            main(["drawing.dwg"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
