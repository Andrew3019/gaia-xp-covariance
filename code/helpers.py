import glob
import numpy as np
import pandas as pd

DATA = "../data/"


def parse(s):
    # arrays are stored as strings like "(1.0, 2.0)" or "[1.0,2.0]"
    return np.array(s.strip("()[]").split(","), dtype=float)  # (55,) or (1485,)


def covariance(errors, corr):
    # rebuild the 55x55 covariance from the errors and the packed correlations
    # corr is the lower triangle without the diagonal, row by row
    n = len(errors)  # 55
    R = np.eye(n)  # (55, 55)
    i, j = np.tril_indices(n, k=-1)  # (1485,) each
    R[i, j] = corr
    R[j, i] = corr
    # print(R[:3, :3])
    return errors[:, None] * R * errors[None, :]  # (55, 55)


def load_splitepoch_half(half):
    # half is "A" or "B"
    files = sorted(glob.glob(DATA + "SplitEpoch/SplitEpoch_*_" + half + ".csv"))
    # print(files)
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def coeffs_and_cov(df, band):
    # coefficients and covariances for one band ("bp" or "rp")
    c = np.array([parse(s) for s in df[band + "_coefficients"]])  # (n, 55)
    S = np.array([covariance(parse(e), parse(r))
                  for e, r in zip(df[band + "_coefficient_errors"], df[band + "_coefficient_correlations"])])  # (n, 55, 55)
    # print(c.shape, S.shape)
    return c, S
