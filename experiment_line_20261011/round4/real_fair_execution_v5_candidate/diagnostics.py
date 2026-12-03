"""Bounded failure classification without allocating arbitrary exception repr."""
def exception_summary(exc,limit=2048):
    if type(limit) is not int or not 128<=limit<=4096:raise ValueError('diagnostic byte budget')
    name=type(exc).__name__[:128]
    # Inspect at most the already allocated first argument, never str(exc),
    # repr(arg), a whole tuple, traceback serialization or arbitrary properties.
    args=BaseException.args.__get__(exc)
    first=args[0] if args else None
    detail=first[:(limit-160)//4] if type(first) is str else ''
    return name+(': '+detail if detail else '')
