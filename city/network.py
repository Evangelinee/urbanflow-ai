"""Directed road inventory for Fujairah. Run python -m city.network."""
import csv
from pathlib import Path
from collections import Counter
from shapely.geometry import LineString
from geometry import local, WIDTHS
from .extent import extent
from .prepare import load


def directions(tags):
    for key in ('motorcar', 'motor_vehicle', 'vehicle', 'access'):
        if key in tags:
            if tags[key] in ('no', 'private'):
                return ()
            break
    default = 'yes' if tags.get('junction') == 'roundabout' or tags['highway'] == 'motorway' else 'no'
    value = tags.get('oneway:motorcar', tags.get('oneway', default))
    if value in ('yes', '1', 'true'):
        return (1,)
    if value == '-1':
        return (-1,)
    return (1, -1) if value in ('no', 'false', '0') else ()


def edges():
    boundary, _ = extent()
    nodes, ways, _ = load()
    xy = {i: local(x, y) for i, (_, _, x, y) in nodes.items()}
    for way, (_, tags, ids) in sorted(ways.items()):
        road = tags.get('highway', '')
        if road.removesuffix('_link') not in WIDTHS or tags.get('area') == 'yes':
            continue
        for a, b in zip(ids, ids[1:]):
            if xy[a] == xy[b]:
                continue
            segment = LineString([xy[a], xy[b]])
            if not boundary.covers(segment):
                continue
            for sign in directions(tags):
                u, v = (a, b) if sign == 1 else (b, a)
                yield (way, road, u, v, *nodes[u][2:], *nodes[v][2:], segment.length)


def export(path=Path('outputs/network/edges.csv')):
    path.parent.mkdir(parents=True, exist_ok=True)
    vertices, counts = set(), Counter()
    with path.open('w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow('way_id highway from_id to_id from_lon from_lat to_lon to_lat length_m'.split())
        for row in edges():
            writer.writerow(row)
            vertices.update(row[2:4])
            counts[row[1]] += 1
    print(len(vertices), 'nodes', sum(counts.values()), 'directed edges', counts)


if __name__ == '__main__':
    export()
