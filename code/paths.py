"""Folders used by all Python scripts. Set CROSSCLIMATEPV_DATA if the data are not in data/."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get('CROSSCLIMATEPV_DATA', ROOT/'data'))
PROTOCOL, RESULTS = ROOT/'protocol', ROOT/'results'
for p in ('protocol', 'series', 'v4/sets', 'v4/pred', 'v6/sets', 'v6/pred', 'v6/pred_gbm', 'v6/stats'): (DATA/p).mkdir(parents=True, exist_ok=True)
