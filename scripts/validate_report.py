"""Structural report gate. Empty error list is not evidence of factual accuracy."""
import re
from scripts.deduplicate import canonicalize_url
from scripts.validate_claims import validate_claims
from scripts.source_graph import validate_source_graph
CITATION=re.compile(r'\[(E[1-9]\d*)\]')
CLAIM=re.compile(r'\[(C[1-9]\d*)\]')
SECTION=re.compile(r'^##\s+\[([^\]\n]+)\]\s+.+$')
HEADING=re.compile(r'^#{1,2}\s+(.+?)\s*$')

def sections_of(report:str)->tuple[dict,dict,bool]:
    sections={}; named={}; current=None; duplicate=False; fence=None
    for line in report.splitlines():
        strip=line.lstrip()
        if strip.startswith(('```','~~~')):
            marker=strip[:3]
            if fence==marker: fence=None
            elif fence is None: fence=marker
            continue
        if fence: continue
        m=SECTION.match(line)
        if m:
            key=m.group(1); duplicate|=key in sections; sections.setdefault(key,[]); current=sections[key]; continue
        h=HEADING.match(line)
        if h:
            key=h.group(1).strip().casefold(); named.setdefault(key,[]); current=named[key]; continue
        if current is not None: current.append(line)
    return {k:'\n'.join(v) for k,v in sections.items()},{k:'\n'.join(v) for k,v in named.items()},duplicate

def validate_report(report:str,coverage:list[dict],evidence:list[dict],expected_sections:list[str],*,claims:list[dict]|None=None,graph:dict|None=None,require_revision2:bool=False)->list[str]:
    errors=set(); ev={}; expected=set(expected_sections); seen=set(); sections,named,duplicate=sections_of(report)
    if duplicate or len(expected)!=len(expected_sections): errors.add('duplicate-section')
    if expected-set(sections) or set(sections)-expected: errors.add('missing-section')
    for e in evidence:
        eid=e.get('id')
        if eid in ev: errors.add('duplicate-evidence')
        ev[eid]=e
        if not isinstance(eid,str) or not re.fullmatch(r'E[1-9]\d*',eid) or not all(isinstance(e.get(k),str) and e[k].strip() for k in ('title','claim','accessed_at')) or e.get('kind') not in ('evidence','inference','conflict','unknown'): errors.add('invalid-evidence')
        try: canonicalize_url(e.get('url'))
        except (ValueError,TypeError): errors.add('invalid-evidence')
        if require_revision2 and (not e.get('source_id') or not e.get('locator')): errors.add('invalid-evidence')
    all_cited=set(CITATION.findall(report))
    if all_cited-set(ev): errors.add('unknown-citation')
    limitations=named.get('limitações',''); conflicts=named.get('conflitos','')
    for row in coverage:
        sid=row.get('section_id'); status=row.get('status'); ids=row.get('evidence_ids',[])
        if sid in seen: errors.add('duplicate-section')
        seen.add(sid)
        if sid not in expected: errors.add('missing-section')
        if status not in ('supported','limited'): errors.add('pending-section')
        if not isinstance(ids,list): errors.add('missing-evidence'); continue
        if any(i not in ev for i in ids): errors.add('missing-evidence')
        if status=='supported':
            if not any(ev.get(i,{}).get('kind') in ('evidence','conflict') for i in ids): errors.add('missing-evidence')
            if any(i not in set(CITATION.findall(sections.get(sid,''))) for i in ids): errors.add('uncited-evidence')
        if status=='limited' and (not str(row.get('limitation') or '').strip() or sid not in limitations or not limitations.strip()): errors.add('missing-limitation')
    if seen!=expected: errors.add('missing-section')
    for eid,e in ev.items():
        if e.get('kind')=='conflict' and eid not in set(CITATION.findall(conflicts)): errors.add('missing-conflict')
    if require_revision2 and (claims is None or graph is None): errors.add('missing-review')
    if graph is not None: errors.update(validate_source_graph(graph,evidence))
    if claims is not None:
        errors.update(validate_claims(claims,evidence,expected_sections)); claim_ids={c.get('id') for c in claims}
        if set(CLAIM.findall(report))-claim_ids: errors.add('unknown-claim')
        omitted={c.get('id') for c in claims if c.get('presentation')=='omitted'}
        for body in [*sections.values(), named.get('executive summary','')]:
            if omitted.intersection(CLAIM.findall(body)): errors.add('omitted-claim-present')
        for sid in expected:
            relevant=[c for c in claims if c.get('section_id')==sid and c.get('presentation')!='omitted']
            if require_revision2 and any(r.get('section_id')==sid and r.get('status')=='supported' for r in coverage) and not relevant: errors.add('missing-review')
            for c in relevant:
                body=sections.get(sid,'')
                if c.get('id') not in set(CLAIM.findall(body)): errors.add('uncited-claim')
                if any(eid not in set(CITATION.findall(body)) for eid in c.get('evidence_for',[])): errors.add('uncited-evidence')
                if any(eid not in set(CITATION.findall(conflicts)) for eid in c.get('evidence_against',[])): errors.add('missing-conflict')
    return sorted(errors)
