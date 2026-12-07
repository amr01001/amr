#!/usr/bin/env python3
"""AZ-REGEN CAD Toolkit 0.1.0: read-only ASCII DXF unit audit.

Usage: python cad_units.py drawing.dxf [drawing2.dxf ...] [--expected cm]
       python cad_units.py --self-test
Requires Python 3.9+; no dependencies. Licensed under Apache-2.0.
"""
import argparse
import json
from pathlib import Path
import sys
import unittest

UNITS = {0: 'unitless', 1: 'in', 2: 'ft', 3: 'mi', 4: 'mm', 5: 'cm',
         6: 'm', 7: 'km', 8: 'microinch', 9: 'mil', 10: 'yd',
         11: 'angstrom', 12: 'nm', 13: 'um', 14: 'dm', 15: 'dam',
         16: 'hm', 17: 'gm', 18: 'au', 19: 'ly', 20: 'pc',
         21: 'us-ft', 22: 'us-in', 23: 'us-yd', 24: 'us-mi'}


def read_units(data):
    if data.startswith(b'AutoCAD Binary DXF'):
        raise ValueError('Binary DXF is not supported; export ASCII DXF.')
    lines = data.decode('utf-8-sig', errors='replace').splitlines()
    if len(lines) % 2:
        raise ValueError('Incomplete DXF group pair.')
    pairs = []
    for i in range(0, len(lines), 2):
        try:
            pairs.append((int(lines[i].strip()), lines[i + 1].strip()))
        except ValueError as exc:
            raise ValueError(f'Invalid group code at line {i + 1}.') from exc
    if not pairs or pairs[-1] != (0, 'EOF'):
        raise ValueError('Missing DXF EOF marker.')
    header = False
    found = []
    for i, pair in enumerate(pairs):
        if pair == (0, 'SECTION'):
            header = i + 1 < len(pairs) and pairs[i + 1] == (2, 'HEADER')
        elif pair == (0, 'ENDSEC'):
            header = False
        elif header and pair == (9, '$INSUNITS'):
            if i + 1 >= len(pairs) or pairs[i + 1][0] != 70:
                raise ValueError('Missing $INSUNITS group 70 value.')
            found.append(int(pairs[i + 1][1]))
    if len(found) > 1:
        raise ValueError('Duplicate $INSUNITS variables.')
    return found[0] if found else None


def audit(path, expected='cm'):
    result = {'file': str(path), 'expected': expected}
    try:
        if path.suffix.lower() != '.dxf':
            raise ValueError('Only ASCII DXF files are supported.')
        code = read_units(path.read_bytes())
        actual = UNITS.get(code)
        result.update(unit_code=code, declared_unit=actual)
        if actual is None or actual == 'unitless':
            result.update(status='unknown', message='Units are not reliably declared.')
        else:
            result.update(status='pass' if actual == expected else 'mismatch')
    except (OSError, ValueError) as exc:
        result.update(status='error', message=str(exc))
    return result


class UnitTests(unittest.TestCase):
    @staticmethod
    def fixture(value='5', code='70'):
        return f'0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n{code}\n{value}\n0\nENDSEC\n0\nEOF\n'.encode()

    def test_cm(self):
        self.assertEqual(read_units(self.fixture()), 5)

    def test_mm(self):
        self.assertEqual(read_units(self.fixture('4')), 4)

    def test_missing(self):
        self.assertIsNone(read_units(b'0\nSECTION\n2\nHEADER\n0\nENDSEC\n0\nEOF\n'))

    def test_binary(self):
        with self.assertRaises(ValueError):
            read_units(b'AutoCAD Binary DXF\r\n')

    def test_invalid_group(self):
        with self.assertRaises(ValueError):
            read_units(self.fixture(code='40'))

    def test_audit(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'test.dxf'
            for value, status in [('5', 'pass'), ('4', 'mismatch'), ('0', 'unknown'), ('99', 'unknown')]:
                original = self.fixture(value)
                path.write_bytes(original)
                self.assertEqual(audit(path)['status'], status)
                self.assertEqual(path.read_bytes(), original)
            self.assertEqual(audit(Path(folder) / 'absent.dxf')['status'], 'error')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', type=Path)
    parser.add_argument('--expected', choices=[v for k, v in UNITS.items() if k], default='cm')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        return 0 if unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(UnitTests)).wasSuccessful() else 1
    if not args.files:
        parser.error('Provide at least one DXF file or --self-test.')
    reports = [audit(path, args.expected) for path in args.files]
    print(json.dumps(reports, indent=2, ensure_ascii=True))
    if any(r['status'] == 'error' for r in reports):
        return 2
    return 0 if all(r['status'] == 'pass' for r in reports) else 1


if __name__ == '__main__':
    sys.exit(main())
