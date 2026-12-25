"""Small helpers that behave like the Stata commands the authors use."""
import numpy as np


def f32(x):
    """Stata keeps a generated variable in single precision unless told otherwise."""
    return np.asarray(x, dtype=np.float64).astype(np.float32)


def percentile(x, p):
    """Percentile as in 'summarize, detail': position n*p/100, the mean of two
    neighbours when the position is a whole number, else the next value up."""
    x = np.sort(np.asarray(x, dtype=np.float64))
    n = len(x)
    pos = n * p          # n and p are integers, so the test for a whole number is exact
    if pos % 100 == 0:
        k = pos // 100
        return (x[k - 1] + x[k]) / 2
    return x[pos // 100]


def ols_robust(y, X):
    """Least squares with 'robust' errors: White, times n/(n-k)."""
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    n, k = X.shape
    if np.linalg.matrix_rank(X) < k:
        raise ValueError("collinear regressors")
    inv = np.linalg.inv(X.T @ X)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    V = inv @ ((X * (e ** 2)[:, None]).T @ X) @ inv * n / (n - k)
    return b, V, n - k
