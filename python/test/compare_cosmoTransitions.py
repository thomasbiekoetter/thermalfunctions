import time
import numpy as np
from pythermalfunctions.jexact import Jb
from pythermalfunctions.jexact import Jf
from pythermalfunctions.jspline import Jb_spline
from pythermalfunctions.jspline import Jf_spline
from cosmoTransitions import finiteT
from cosmoTransitions.finiteT import Jb_exact2 as Jb_cosmo
from cosmoTransitions.finiteT import Jf_exact2 as Jf_cosmo

# Only needed for the runtime of our spline for arrays
try:
    import torch
    from pythermalfunctions.jtorch import Jb as Jb_torch
except ImportError:
    torch = None


# The splines of cosmoTransitions only accept arrays with numpy >= 2
def Jb_cosmo_spline(ysq):
    return finiteT.Jb_spline(np.array([ysq]))[0]


def Jf_cosmo_spline(ysq):
    return finiteT.Jf_spline(np.array([ysq]))[0]


def get_runtime(func, arg, N):
    """Runtime per call in microseconds."""
    start = time.perf_counter()
    for i in range(N):
        func(arg)
    end = time.perf_counter()
    return (end - start) / N * 1e6


ysqs = (-20.0, -4.0, 4.0, 20.0)

print()
for name, funcs, ysq_min in (
        ("Jb", (Jb, Jb_spline, Jb_cosmo, Jb_cosmo_spline), finiteT._xbmin),
        ("Jf", (Jf, Jf_spline, Jf_cosmo, Jf_cosmo_spline), finiteT._xfmin)):
    for ysq in ysqs:
        res = [func(ysq) for func in funcs]
        print(f"{name}, ysq = {ysq}")
        print(f"  exact        = {res[0]:.12f}")
        print(f"  spline       = {res[1]:.12f}")
        print(f"  cosmo exact  = {res[2]:.12f}")
        print(f"  cosmo spline = {res[3]:.12f}", end="")
        print("  (constant here)" if ysq < ysq_min else "")
    print(f"Spline of cosmoTransitions is constant for ysq < {ysq_min:.2f}")
    print()

print("Runtime of Jb per call in microseconds:")
print(f"{'':6} {'exact':>9} {'spline':>9} {'cosmo':>9} {'cosmo':>9}")
print(f"{'ysq':>6} {'':>9} {'':>9} {'exact':>9} {'spline':>9}")
for ysq in ysqs:
    times = [get_runtime(func, ysq, 3000)
             for func in (Jb, Jb_spline, Jb_cosmo, Jb_cosmo_spline)]
    print(f"{ysq:6.1f}" + "".join(f" {t:9.1f}" for t in times))
print()

# Range in which both splines are valid
ysq_arr = np.linspace(-3.5, 20, 100_000)
print(f"Runtime of splines of Jb for an array with {ysq_arr.size} values,")
print("per value in microseconds:")
runtime = get_runtime(finiteT.Jb_spline, ysq_arr, 20) / ysq_arr.size
print(f"  cosmo spline   {runtime:.4f}")
if torch is None:
    print("  spline (torch) not available, needs PyTorch")
else:
    ysq_torch = torch.from_numpy(ysq_arr)
    runtime = get_runtime(Jb_torch, ysq_torch, 20) / ysq_arr.size
    print(f"  spline (torch) {runtime:.4f}")
    diff = Jb_torch(ysq_torch).numpy() - finiteT.Jb_spline(ysq_arr)
    print(f"  Max. difference of the values: {np.max(np.abs(diff)):.1e}")
print()
