import unittest
import ezdxf
from blockcheck import inspect_blocks

class BlockTests(unittest.TestCase):
    def test_nested_and_repeated(self):
        doc = ezdxf.new()
        child = doc.blocks.new('child')
        child.add_line((0, 0), (1, 0))
        parent = doc.blocks.new('parent')
        parent.add_blockref('child', (0, 0))
        for _ in range(2):
            doc.modelspace().add_blockref('parent', (0, 0))
        result = inspect_blocks(doc)
        self.assertEqual(result['reachable_definitions'], 2)
        self.assertEqual(result['definition_entity_counts'], {'INSERT': 1, 'LINE': 1})

    def test_cycle(self):
        doc = ezdxf.new()
        block = doc.blocks.new('loop')
        block.add_blockref('loop', (0, 0))
        doc.modelspace().add_blockref('loop', (0, 0))
        self.assertEqual(inspect_blocks(doc)['reachable_definitions'], 1)

    def test_missing(self):
        doc = ezdxf.new()
        doc.modelspace().add_blockref('missing', (0, 0))
        self.assertEqual(inspect_blocks(doc)['missing_definitions'], ['missing'])

    def test_external(self):
        doc = ezdxf.new()
        block = doc.blocks.new('external')
        block.block.dxf.flags = 4
        block.add_line((0,0), (1,0))
        doc.modelspace().add_blockref('external', (0,0))
        result = inspect_blocks(doc)
        self.assertEqual(result['external_definitions'], ['external'])
        self.assertEqual(result['definition_entity_counts'], {})
