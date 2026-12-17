import os
def limit():
    n=int(os.getenv('RENAISSANCE_MAX_REQUESTS','21'))
    if not 0<=n<=200: raise ValueError('RENAISSANCE_MAX_REQUESTS must be 0 through 200.')
    return n
def require(planned):
    if planned>limit():
        raise ValueError(f'Budget exceeded. Planned {planned} requests, limit {limit()} per launch. Reduce participants or rounds, or set RENAISSANCE_MAX_REQUESTS explicitly.')
