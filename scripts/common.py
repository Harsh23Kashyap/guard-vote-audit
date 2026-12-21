"""Paths shared by the runners. The data root is the extracted Zenodo 21848587 archive in the shared cache."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PR_ROOT = os.path.dirname(os.path.dirname(PKG))
TOOLKIT = os.path.join(PR_ROOT, "toolkit")
DATA_ROOT = os.environ.get("PG_DATA_ROOT", os.path.join(PR_ROOT, "cache", "datasets", "provenanceguard-zenodo-21848587", "extracted"))
CLONE_ROOT = os.path.join(PR_ROOT, "cache", "src", "ProvenanceGuard")

for p in (os.path.join(PKG, "src"), TOOLKIT):
    if p not in sys.path:
        sys.path.insert(0, p)
