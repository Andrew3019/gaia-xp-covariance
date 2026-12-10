# downloads the split-epoch set and the G magnitudes for its stars into data/
# run from code/: python download_data.py
import glob
import hashlib
import os
import tarfile
import urllib.request

import pandas as pd
import pyvo
from astropy.table import Table

DATA = "../data/"
os.makedirs(DATA, exist_ok=True)

# split-epoch set (De Angeli et al. 2023, Appendix D)
if not os.path.exists(DATA + "SplitEpoch"):
    print("downloading SplitEpoch.tar.gz")
    urllib.request.urlretrieve("https://zenodo.org/records/6802734/files/SplitEpoch.tar.gz?download=1", DATA + "SplitEpoch.tar.gz")
    # checksum from Zenodo
    print(hashlib.md5(open(DATA + "SplitEpoch.tar.gz", "rb").read()).hexdigest() == "075877d39290063afc89ba3159d74b79")
    with tarfile.open(DATA + "SplitEpoch.tar.gz") as t:
        t.extractall(DATA + "SplitEpoch")
    os.remove(DATA + "SplitEpoch.tar.gz")

# source_ids that are in both halves
if not os.path.exists(DATA + "splitepoch_source_ids.csv"):
    ids = {}
    for h in ["A", "B"]:
        files = sorted(glob.glob(DATA + "SplitEpoch/*_" + h + ".csv"))
        ids[h] = set(pd.concat([pd.read_csv(f, usecols=["source_id"]) for f in files]).source_id)
    pd.DataFrame({"source_id": sorted(ids["A"] & ids["B"])}).to_csv(DATA + "splitepoch_source_ids.csv", index=False)

# G mag and colour for those stars, from the GAVO Gaia DR3 mirror (they are spread over the whole sky)
if not os.path.exists(DATA + "gaia_source_splitepoch.csv.gz"):
    ids = pd.read_csv(DATA + "splitepoch_source_ids.csv")
    tap = pyvo.dal.TAPService("https://dc.g-vo.org/tap")
    q = """SELECT g.source_id, g.phot_g_mean_mag, g.phot_bp_mean_mag, g.phot_rp_mean_mag, g.ra, g.dec
           FROM gaia.dr3lite AS g JOIN TAP_UPLOAD.ids AS u ON g.source_id = u.source_id"""
    parts = []
    for i in range(0, len(ids), 10000):
        print("looking up stars", i, "to", i + 10000)
        t = Table.from_pandas(ids.iloc[i:i + 10000])
        parts.append(tap.run_async(q, uploads={"ids": t}, maxrec=20000, timeout=600).to_table().to_pandas())
    df = pd.concat(parts)
    df["bp_rp"] = df.phot_bp_mean_mag - df.phot_rp_mean_mag
    df.to_csv(DATA + "gaia_source_splitepoch.csv.gz", index=False)

print("done")
