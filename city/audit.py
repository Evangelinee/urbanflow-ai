"""Build legal transitions for the cached, static motorcar inventory."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import networkx as nx
from .network import edges, load, export

OUT = Path('outputs/network')


def compile_rules(rows, relations):
    incoming, outgoing, by_way = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, (way, _, a, b, *_) in enumerate(rows):
        incoming[b].append(i)
        outgoing[a].append(i)
        by_way[way].append(i)
    blocked, history, report = set(), defaultdict(set), []
    for rid, (_, tags, members) in sorted(relations.items()):
        if tags.get('type') != 'restriction':
            continue
        rule = tags['restriction']
        roles = {role: (typ, ref) for typ, ref, role in members}
        kind, via = roles['via']
        src, dst = roles['from'][1], roles['to'][1]
        if rule not in ('only_straight_on', 'no_right_turn', 'no_u_turn') or len(members)!=3:
            raise ValueError(rid)
        matches = 0
        if kind == 'node':
            ins = [i for i in incoming[via] if rows[i][0] == src]
            outs = [j for j in outgoing[via] if rows[j][0] == dst]
            for i in ins:
                for j in outgoing[via]:
                    if rule.startswith('only'):
                        if j not in outs:
                            blocked.add((i,j))
                    elif j in outs and (src != dst or rows[i][2] == rows[j][3]):
                        blocked.add((i,j))
            matches = len(ins)*len(outs)
        else:
            # All via ways in this snapshot are single segments.
            if rule != 'no_u_turn' or len({frozenset(rows[k][2:4]) for k in by_way[via]}) > 1:
                raise ValueError(rid)
            for k in by_way[via]:
                for i in incoming[rows[k][2]]:
                    for j in outgoing[rows[k][3]]:
                        if rows[i][0] == src and rows[j][0] == dst:
                            history[i,k].add(j)
                            matches += 1
        report.append((rid, rule, kind, via, matches))
    return outgoing, blocked, history, report


def transitions(rows, outgoing, blocked, history):
    # A state is the current edge and any forbidden next edges inherited on entry.
    graph = nx.DiGraph()
    stack = [(i, ()) for i in range(len(rows))]
    visited = set()
    while stack:
        state = stack.pop()
        if state in visited:
            continue
        visited.add(state)
        graph.add_node(state)
        i, avoid = state
        a, b = rows[i][2:4]
        for j in outgoing[b]:
            if j in avoid or (i,j) in blocked or rows[j][3] == a:
                continue
            target = (j, tuple(sorted(history.get((i,j), ()))))
            graph.add_edge(state, target, length=rows[j][-1])
            if target not in visited:
                stack.append(target)
    return graph


def run():
    export()
    rows = list(edges())
    out, blocked, history, report = compile_rules(rows, load()[2])
    graph = transitions(rows, out, blocked, history)
    weak = list(nx.weakly_connected_components(nx.DiGraph((r[2],r[3]) for r in rows)))
    parts = list(nx.strongly_connected_components(graph))
    core = {i for i,_ in max(parts,key=len)}
    stats = dict(nodes=sum(map(len,weak)), weak_components=len(weak),
                 largest_weak_nodes=max(map(len,weak)), edges=len(rows),
                 states=len(graph), transitions=graph.size(), strong_components=len(parts),
                 core_edges=len(core), terminal_states=sum(d==0 for _,d in graph.out_degree),
                 relations=len(report), matched=sum(bool(r[-1]) for r in report))
    print(stats)
    (OUT/'audit.json').write_text(json.dumps(stats,indent=2))
    with (OUT/'restrictions.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['relation','rule','via_type','via_id','matching_paths'])
        writer.writerows(report)
    with (OUT/'transitions.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['state','edge','next_state','next_edge'])
        ids = {s:i for i,s in enumerate(graph)}
        for s in graph:
            for t in graph[s]:
                writer.writerow([ids[s],s[0],ids[t],t[0]])
    from .network_map import draw
    from .extent import extent, local, s
    nodes, ways, _ = load()
    polygon, _ = extent()
    flags = [local(*nodes[v][2:]) for _,_,kind,v,m in report
             if kind == "node" and not m and polygon.covers(s.Point(local(*nodes[v][2:])))]
    draw(rows, core, OUT, flags)


if __name__ == '__main__':
    run()
