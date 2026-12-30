"""Serial coordinator ledger, not billing enforcement or a concurrent process lock."""
from copy import deepcopy

def amount(value,allow_none=False):
    if value is None and allow_none: return
    if type(value) is not int or value<0: raise ValueError('Expected nonnegative integer amount or allowed None')
class BudgetTracker:
    def __init__(self,limit:int,unit:str='firecrawl_credits',provider:str|None=None):
        amount(limit)
        if not unit: raise ValueError('unit required')
        self.limit=limit; self.unit=unit; self.provider=provider; self.entries={}; self.blocked=False
    def reserve(self,operation_id:str,phase:str,provider:str,upper_bound:int|None)->bool:
        amount(upper_bound,True)
        if not operation_id or operation_id in self.entries: raise ValueError('Operation ID must be unique')
        if not provider or not phase: raise ValueError('Provider and phase required')
        if self.provider is not None and provider!=self.provider: return False
        if self.blocked or upper_bound is None: return False
        used=sum(e['actual'] if e['actual'] is not None else e['reserved'] for e in self.entries.values())
        if used+upper_bound>self.limit: return False
        if self.provider is None: self.provider=provider
        self.entries[operation_id]=dict(id=operation_id,phase=phase,provider=provider,reserved=upper_bound,actual=None,status='reserved')
        return True
    def settle(self,operation_id:str,actual:int|None)->None:
        amount(actual,True)
        e=self.entries.get(operation_id)
        if not e or e['status']!='reserved': raise ValueError('Unknown or already settled operation')
        e['actual']=actual
        if actual is None: e['status']='unknown'
        elif actual>e['reserved']: e['status']='incident'; self.blocked=True
        else: e['status']='settled'
    def snapshot(self)->dict:
        return deepcopy(dict(provider=self.provider,unit=self.unit,limit=self.limit,entries=list(self.entries.values()),blocked=self.blocked))
class UsageLedger:
    """Observational ledger for authorized operations without a strict numerical cap."""
    def __init__(self,provider:str,unit:str):
        if not provider or not unit: raise ValueError('Provider and unit required')
        self.provider=provider; self.unit=unit; self.entries={}
    def record(self,operation_id:str,phase:str,actual:int|None,estimated:bool=False):
        amount(actual,True)
        if not operation_id or operation_id in self.entries or not phase: raise ValueError('Unique ID and phase required')
        self.entries[operation_id]=dict(id=operation_id,phase=phase,provider=self.provider,reserved=None,actual=None if estimated else actual,estimate=actual if estimated else None,status='unknown' if actual is None else ('estimated' if estimated else 'measured'))
    def snapshot(self): return deepcopy(dict(provider=self.provider,unit=self.unit,limit=None,entries=list(self.entries.values()),blocked=False))
