"""Computes the reference values of test/jfunctions.f90 with mpmath.

Each integral is computed with two independent methods:
  1. tanh-sinh rule on the parts between the singularities,
  2. Gauss-Legendre rule on intervals which become smaller
     towards the end points of these parts.
Prints the Fortran arrays, or fails if the methods disagree.

Usage: python validation/jfunctions_reference.py
"""

from multiprocessing import Pool

from mpmath import cos, exp, log, mp, mpf, nstr, pi, quad, sin, sqrt

mp.dps = 45

YSQ = [
    "-990.0", "-400.0", "-77.0", "-7.7", "-1.0", "-0.1", "-0.001",
    "0.0", "0.001", "0.1", "1.0", "10.0", "100.0", "1000.0",
]

# Allowed relative difference between the two methods
TOL = mpf("1e-22")


def integrand(x, ysq, fermion):
    zsq = x**2 + ysq
    z = sqrt(abs(zsq))
    if zsq >= 0:
        res = -log(1 + exp(-z)) if fermion else log(1 - exp(-z))
    else:
        res = -log(abs(2 * cos(z / 2))) if fermion else log(abs(2 * sin(z / 2)))
    return x**2 * res


def get_parts(ysq, fermion):
    """End points of the parts, and start of the exponential tail."""
    if ysq >= 0:
        return [mpf(0)]
    theta_max = sqrt(-ysq)
    theta = pi if fermion else mpf(0)
    points = {mpf(0), theta_max}
    while theta < theta_max:
        points.add(sqrt(theta_max**2 - theta**2))
        theta += 2 * pi
    return sorted(points)


def tanh_sinh(ysq, fermion):
    def f(x):
        return integrand(x, ysq, fermion)

    parts = get_parts(ysq, fermion)
    res = mpf(0)
    for x1, x2 in zip(parts, parts[1:]):
        res += quad(f, [x1, x1 + (x2 - x1) * mpf("0.37"), x2], maxdegree=11)
    tail = [0, mpf("0.3"), 2, 7, 25, 60, 180]
    res += quad(f, [parts[-1] + t for t in tail], maxdegree=11)
    return res


def gauss_legendre(ysq, fermion):
    def f(x):
        return integrand(x, ysq, fermion)

    # Relative distances to the end point: 0, 8**-30, ..., 1/8, 1
    grid = [mpf(0)] + [mpf(8) ** (-n) for n in range(30, -1, -1)]
    parts = get_parts(ysq, fermion)
    res = mpf(0)
    for x1, x2 in zip(parts, parts[1:]):
        half = (x2 - x1) / 2
        points = [x1 + half * g for g in grid]
        points += [x2 - half * g for g in reversed(grid[:-1])]
        res += quad(f, points, method="gauss-legendre", maxdegree=6)
    points = [parts[-1] + g for g in grid + [3, 7, 15, 30, 60, 110, 180]]
    res += quad(f, points, method="gauss-legendre", maxdegree=6)
    return res


def compute(args):
    ysq, fermion = args
    res = tanh_sinh(mpf(ysq), fermion)
    diff = abs(gauss_legendre(mpf(ysq), fermion) / res - 1)
    return res, diff


def to_fortran(x):
    return nstr(x, 36, min_fixed=0, max_fixed=0) + "_wp"


def main():
    tasks = [(ysq, fermion) for fermion in (False, True) for ysq in YSQ]
    with Pool(4) as pool:
        results = pool.map(compute, tasks, chunksize=1)

    for (ysq, fermion), (_, diff) in zip(tasks, results):
        name = "Jf" if fermion else "Jb"
        print(f"! {name}({ysq}): difference of methods {nstr(diff, 2)}")

    num = len(YSQ)
    for name, res in (("Jb", results[:num]), ("Jf", results[num:])):
        print(f"  real(wp), parameter :: {name}_ref(num) = [  &")
        print(",  &\n".join("    " + to_fortran(r[0]) for r in res) + "]")

    if max(r[1] for r in results) > TOL:
        raise SystemExit("The two methods disagree.")


if __name__ == "__main__":
    main()
