"""Literal excerpt verification against supplied retrieved text, no semantic inference."""
import unicodedata

def normalized(text: str) -> str:
    return ' '.join(unicodedata.normalize('NFC',text).split())
def verify_excerpt(excerpt:str,retrieved_text:str|None)->str:
    if not isinstance(excerpt,str) or not excerpt.strip(): return 'not_found'
    if retrieved_text is None: return 'unavailable'
    if excerpt in retrieved_text: return 'exact'
    if normalized(excerpt) in normalized(retrieved_text): return 'normalized'
    return 'not_found'
