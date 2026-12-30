"""Validate declared provenance; a domain/DOI does not establish independence automatically."""
import re
from scripts.deduplicate import canonicalize_url
RELATIONS={'cites','derives_from','republishes','supersedes'}
def validate_source_graph(graph: dict, evidence: list[dict]) -> list[str]:
    errors=set(); nodes={}
    for n in graph.get('nodes',[]):
        sid=n.get('id')
        if sid in nodes: errors.add('duplicate-source')
        if not isinstance(sid,str) or not re.fullmatch(r'S[1-9]\d*',sid): errors.add('invalid-origin')
        try: canonicalize_url(n.get('canonical_url'))
        except (ValueError,TypeError): errors.add('invalid-origin')
        if n.get('source_group') is not None and (not isinstance(n['source_group'],str) or not n['source_group'].strip()): errors.add('inconsistent-group')
        nodes[sid]=n
    for sid,n in nodes.items():
        origin=n.get('primary_origin_id'); visited={sid}
        while origin is not None:
            if origin in visited or origin not in nodes: errors.add('invalid-origin'); break
            if nodes[origin].get('source_group')!=n.get('source_group'): errors.add('inconsistent-group')
            visited.add(origin); origin=nodes[origin].get('primary_origin_id')
    for edge in graph.get('edges',[]):
        a,b,rel=edge.get('from'),edge.get('to'),edge.get('relation')
        if a not in nodes or b not in nodes or a==b or rel not in RELATIONS: errors.add('unknown-edge'); continue
        if rel in ('derives_from','republishes') and nodes[a].get('source_group')!=nodes[b].get('source_group'): errors.add('inconsistent-group')
    for e in evidence:
        sid=e.get('source_id')
        if sid not in nodes: errors.add('unknown-source')
        elif e.get('source_group')!=nodes[sid].get('source_group'): errors.add('inconsistent-group')
    return sorted(errors)
def independent_groups(source_ids: list[str], graph: dict) -> set[str]:
    wanted=set(source_ids)
    return {n['source_group'] for n in graph.get('nodes',[]) if n.get('id') in wanted and isinstance(n.get('source_group'),str) and n['source_group'].strip()}
