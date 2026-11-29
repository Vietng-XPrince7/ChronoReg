"""Per-request inference allowance for Advisor Auto, not research or startup.
Network timeouts are socket timeouts, not cancellation of remote computation.
"""
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
import time

SECONDS=25.0
MAX_CALLS=2
GENERAL_ADVICE_COLD_SECONDS=75.0
@dataclass
class Budget:
    start:float
    deadline:float
    calls:int=0
    exhausted:bool=False
    public_synthesis_finished:bool=False
CURRENT=ContextVar('advisor_interactive_budget',default=None)

def interactive(fn):
    @wraps(fn)
    def wrapper(req):
        if req.experience!='advisor' or req.force_engine not in (None,'auto'):
            return fn(req)
        start=time.monotonic();token=CURRENT.set(Budget(start,start+SECONDS))
        try:return fn(req)
        finally:CURRENT.reset(token)
    return wrapper

def allow_general_advice_cold_start():
    """Only called from the isolated general-knowledge 4B inference path.
    Preserve the existing public-source/compound/research budgets and call limit.
    """
    b=CURRENT.get()
    if b is not None and b.calls==0 and not b.exhausted and not b.public_synthesis_finished and time.monotonic()<b.deadline:
        b.deadline=max(b.deadline,b.start+GENERAL_ADVICE_COLD_SECONDS)

def limit_timeout(default):
    b=CURRENT.get()
    if b is None:return default
    remaining=b.deadline-time.monotonic()
    if b.public_synthesis_finished:
        raise TimeoutError('Additional public inference suppressed after synthesis')
    if b.calls>=MAX_CALLS or remaining<1:
        b.exhausted=True
        raise TimeoutError('Advisor interactive inference budget exhausted')
    b.calls+=1
    return min(float(default),remaining)

def finish_public_synthesis():
    b=CURRENT.get()
    if b is not None:b.public_synthesis_finished=True

def annotate(result):
    b=CURRENT.get()
    if b is None:return result
    elapsed=time.monotonic()-b.start
    result.setdefault('metadata',{}).update(interactive_elapsed_ms=round(elapsed*1000),interactive_model_calls=b.calls,interactive_budget_exhausted=b.exhausted or elapsed>=b.deadline-b.start,interactive_public_synthesis_finished=b.public_synthesis_finished)
    return result
