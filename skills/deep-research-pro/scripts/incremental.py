"""Basic snapshot and link integrity; freshness decisions belong to the researcher."""
from copy import deepcopy

def build_update_state(previous:dict|None,run_id:str,updated_at:str,changed_claim_ids:list[str],affected_sections:list[str],reused_source_ids:list[str],new_source_ids:list[str])->dict:
    if not previous or not previous.get('run_id') or not run_id or run_id==previous['run_id']: raise ValueError('A distinct run ID and existing snapshot are required')
    completed=list(previous.get('completed_sections',[])); pending=list(previous.get('pending_sections',[])); affected=set(affected_sections)
    if not affected<=set(completed+pending): raise ValueError('Unknown affected section')
    result=deepcopy(previous); result.update(run_id=run_id,previous_run_id=previous['run_id'],updated_at=updated_at,type='update',completed_sections=[s for s in completed if s not in affected],pending_sections=list(dict.fromkeys(pending+[s for s in completed if s in affected])),capability_snapshot=[],dispatch_records=[])
    result['change_log']=dict(changed_claim_ids=list(dict.fromkeys(changed_claim_ids)),affected_sections=list(dict.fromkeys(affected_sections)),reused_source_ids=list(dict.fromkeys(reused_source_ids)),new_source_ids=list(dict.fromkeys(new_source_ids)))
    return result

def validate_update(previous:dict,current:dict,claim_ids:list[str],previous_source_ids:list[str],current_source_ids:list[str])->list[str]:
    errors=set(); old=set(previous_source_ids); new=set(current_source_ids); changes=current.get('change_log',{}); affected=set(changes.get('affected_sections',[]))
    if not previous.get('run_id') or current.get('previous_run_id')!=previous.get('run_id') or not current.get('run_id') or current.get('run_id')==previous.get('run_id'): errors.add('invalid-lineage')
    if not old<=new: errors.add('lost-source-history')
    if not set(changes.get('changed_claim_ids',[]))<=set(claim_ids): errors.add('unknown-claim')
    if not set(changes.get('reused_source_ids',[]))<=old&new: errors.add('unknown-reused-source')
    if not set(changes.get('new_source_ids',[]))<=new-old: errors.add('invalid-new-source')
    if not affected<=set(previous.get('completed_sections',[])+previous.get('pending_sections',[])): errors.add('unknown-section')
    if affected&set(current.get('completed_sections',[])) or not affected<=set(current.get('pending_sections',[])): errors.add('affected-not-reopened')
    return sorted(errors)
