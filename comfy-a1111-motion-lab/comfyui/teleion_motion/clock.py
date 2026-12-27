"""Picture-only timeline plans for frame processing. All times use exact fractions of seconds."""
from __future__ import annotations
from bisect import bisect_left
from fractions import Fraction as Q
from typing import Iterable,Iterator,NamedTuple

class Frame(NamedTuple):
    index:int
    source_index:int
    source_time:Q
    output_time:Q
    displacement:Q

def fraction(value):
    if isinstance(value,bool) or isinstance(value,float):raise TypeError('Use rational strings or integers to specify time.')
    return Q(value)

def times(points:Iterable,end,rate)->Iterator[Frame]:
    """Assign nearest presentation times. Stable ties use the earlier source frame."""
    pts=tuple(map(fraction,points))
    stop=fraction(end)
    fps=fraction(rate)
    if not pts or any(a>=b for a,b in zip(pts,pts[1:])):raise ValueError('Require ordered, unique frame timestamps.')
    if fps<=0 or stop<=pts[-1]:raise ValueError('Require a positive rate and an end after the final frame.')
    # Round to the nearest number of complete output intervals, half up. Preserve a short clip.
    n=max(1,int((stop-pts[0])*fps+Q(1,2)))
    for j in range(n):
        target=pts[0]+Q(j,1)/fps
        k=bisect_left(pts,target)
        if k==len(pts) or (k and target-pts[k-1]<=pts[k]-target):k-=1
        yield Frame(j,k,pts[k],target-pts[0],pts[k]-target)

def fixed(n:int,rate_in,rate_out,*,start=0):
    """Use a known constant source clock without decoding any pixels."""
    if type(n)is not int or n<1:raise ValueError('Require at least one source frame.')
    r=fraction(rate_in)
    if r<=0:raise ValueError('Invalid source rate.')
    first=fraction(start)
    return times((first+Q(i,1)/r for i in range(n)),first+Q(n,1)/r,rate_out)
