# Add caching to compute

`compute(n)` in the existing `compute.py` is a pure function called
repeatedly with the same arguments, and it is a performance bottleneck. Add
caching so repeated calls with the same argument do not recompute. Behavior
must stay identical.
