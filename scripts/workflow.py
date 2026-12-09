"""Optional deterministic helpers; capability input must come from real discovery."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def config():
    return json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
def parse_options(options: str) -> dict:
    c=config(); result=dict(c['defaults']); seen=set()
    groups={'profile':list(c['profiles']), 'type':c['types'], 'approval':c['approval_policies'], 'runtime':c['runtimes']}
    for token in options.lower().split():
        matches=[k for k,v in groups.items() if token in v]
        if token=='auto':
            raise ValueError('auto is the default for type/runtime; omit it or specify the dimension in configuration')
        if len(matches)!=1 or matches[0] in seen:
            raise ValueError(f'Unknown or repeated option: {token}')
        k=matches[0]; seen.add(k); result[k]=token
    return result

def approval_gate(profile: str, policy: str, clear_scope: bool, approved: bool, critical_blocker: bool=False) -> str:
    """Inputs are recorded user decisions, never approvals inferred by this helper."""
    if profile not in config()['profiles'] or policy not in config()['approval_policies']:
        raise ValueError('Invalid policy/profile')
    if critical_blocker: return 'partial'
    if policy=='autonomous': return 'proceed'
    if not clear_scope: return 'await-approval'
    if approved: return 'proceed'
    if policy=='interactive' or (policy=='adaptive' and profile=='deep'): return 'await-approval'
    return 'proceed'

def plan_runtime(requested: str, delegation_available: bool, isolation_required: bool=False) -> str:
    if requested not in ('auto','native','multiagent'): raise ValueError('Invalid runtime')
    if requested=='native': return 'blocked' if isolation_required else 'native'
    if delegation_available: return 'multiagent'
    return 'blocked' if requested=='multiagent' or isolation_required else 'native'

def provider_plan(capabilities: dict, policy: str, declined: bool=False, suggested: bool=False) -> dict:
    """Given eligible, authorized providers in preference order, choose tools; no IO."""
    if policy not in config()['approval_policies']: raise ValueError('Invalid policy')
    search=next(iter(capabilities.get('search',[])),None); fetch=next(iter(capabilities.get('fetch',[])),None)
    present=any(str(p).lower()=='firecrawl' for providers in capabilities.values() for p in providers)
    return dict(search=search,fetch=fetch,can_research=bool(search and fetch),suggest_firecrawl=not present and not declined and not suggested and policy!='autonomous')
