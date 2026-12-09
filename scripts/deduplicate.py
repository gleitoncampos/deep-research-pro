"""Conservative URL normalization; never treats different publishers as independent by itself."""
from urllib.parse import urlsplit,urlunsplit,unquote_plus

def canonicalize_url(url: str) -> str:
    if not isinstance(url,str) or not url or any(c.isspace() or ord(c)<32 or ord(c)==127 for c in url): raise ValueError('Invalid URL')
    p=urlsplit(url); scheme=p.scheme.lower()
    if scheme not in ('http','https') or not p.hostname or p.username is not None or p.password is not None: raise ValueError('Expected HTTP(S) URL without credentials')
    host=p.hostname.lower(); port=p.port
    if ':' in host: host=f'[{host}]'
    if port is not None and not ((scheme=='http' and port==80) or (scheme=='https' and port==443)): host+=f':{port}'
    pairs=[]
    for segment in p.query.split('&') if p.query else []:
        key=unquote_plus(segment.partition('=')[0]).lower()
        if not (key.startswith('utm_') or key in ('gclid','fbclid')): pairs.append(segment)
    return urlunsplit((scheme,host,p.path,'&'.join(pairs),''))

def deduplicate_urls(urls: list[str]) -> list[str]:
    return list(dict.fromkeys(canonicalize_url(url) for url in urls))
