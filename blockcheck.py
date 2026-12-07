"""Read-only inventory of locally defined DXF blocks reachable from modelspace."""
from collections import Counter


def inspect_blocks(doc):
    """Count entities once per reachable block definition, not per insertion."""
    pending = [e.dxf.name for e in doc.modelspace().query('INSERT')]
    visited = set()
    types = Counter()
    layers = Counter()
    missing = set()
    external = set()
    while pending:
        name = pending.pop()
        key = name.casefold()
        if key in visited:
            continue
        visited.add(key)
        block = doc.blocks.get(name)
        if block is None:
            missing.add(name)
            continue
        if block.block.dxf.flags & 12:
            external.add(name)
            continue
        for entity in block:
            kind = entity.dxftype()
            types[kind] += 1
            layers[entity.dxf.layer] += 1
            if kind == 'INSERT':
                pending.append(entity.dxf.name)
    return {'reachable_definitions': len(visited) - len(missing),
            'missing_definitions': sorted(missing), 'external_definitions': sorted(external),
            'definition_entity_counts': dict(sorted(types.items())),
            'definition_layer_counts': dict(sorted(layers.items()))}
