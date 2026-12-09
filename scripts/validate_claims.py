"""Check claim records and recorded decisions. Does not evaluate semantic truth."""
import re
ASSESSMENTS={'supported','partially_supported','reasonable_inference','ambiguous','overstated','unsupported','stale_or_superseded','unverified','opinion'}
PRESENTATIONS={'fact','qualified','inference','opinion','omitted'}
REVIEWS={'supported','qualified','rejected','pending'}
ALLOWED={'supported':{'fact','qualified','omitted'},'partially_supported':{'qualified','omitted'},'reasonable_inference':{'inference','omitted'},'ambiguous':{'qualified','omitted'},'opinion':{'opinion','omitted'},'unsupported':{'omitted'},'unverified':{'omitted'},'overstated':{'omitted'},'stale_or_superseded':{'omitted'}}
def validate_claims(claims: list[dict], evidence: list[dict], section_ids: list[str]) -> list[str]:
    errors=set(); seen=set(); ev={e.get('id'):e for e in evidence}; sections=set(section_ids)
    for c in claims:
        cid=c.get('id'); assessment=c.get('assessment'); presentation=c.get('presentation'); review=c.get('semantic_review')
        if cid in seen: errors.add('duplicate-claim')
        seen.add(cid)
        if not isinstance(cid,str) or not re.fullmatch(r'C[1-9]\d*',cid) or not str(c.get('statement','')).strip() or not isinstance(c.get('statement'),str): errors.add('invalid-assessment')
        if assessment not in ASSESSMENTS or presentation not in PRESENTATIONS or review not in REVIEWS or c.get('confidence') not in ('low','medium','high','unknown'): errors.add('invalid-assessment')
        if c.get('section_id') not in sections: errors.add('unknown-section')
        if not isinstance(c.get('rationale'),str) or not c['rationale'].strip(): errors.add('missing-rationale')
        f=c.get('evidence_for',[]); a=c.get('evidence_against',[])
        if not isinstance(f,list) or not isinstance(a,list): errors.add('unknown-evidence'); continue
        if any(i not in ev for i in f+a): errors.add('unknown-evidence')
        if review not in REVIEWS or review=='pending': errors.add('missing-review')
        if presentation not in ALLOWED.get(assessment,set()): errors.add('unsupported-factual-claim')
        if presentation in ('fact','qualified','inference'):
            if review not in ('supported','qualified') or (presentation=='fact' and review!='supported'): errors.add('unsupported-factual-claim')
            if not any(ev.get(i,{}).get('kind')=='evidence' for i in f): errors.add('unsupported-factual-claim')
    return sorted(errors)
