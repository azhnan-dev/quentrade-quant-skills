"""Hitung ulang return tiap trade dari candle mentah, terpisah dari simulator.

python recheck.py DATA_DIR trades.csv.gz
"""
import sys

import numpy as np
import pandas as pd

D = sys.argv[1].rstrip("/") + "/"
t = pd.read_csv(sys.argv[2]); t=t[(t.param_set=="base")&(t.variant=="perbaikan")]
for c in("entry_ts","exit_ts"): t[c]=pd.to_datetime(t[c],utc=True)
print("why",t.why.value_counts().to_dict())
mx=0;n=0
for (p,tf),g in t.groupby(["pair","tf"]):
    k=pd.read_csv(f"{D}{p}-{tf}.csv.gz"); k.index=pd.to_datetime(k.open_time,unit="ms",utc=True)
    f=pd.read_csv(f"{D}{p}-funding.csv.gz"); ft=pd.to_datetime((f.time/60000).round()*60000,unit="ms",utc=True)
    # funding dinilai pada open bar berjalan
    px=k.open.reindex(ft,method="ffill").to_numpy(); cum=np.r_[0,np.cumsum(f.rate.to_numpy()*px)]
    a=np.searchsorted(ft,g.entry_ts,side="right"); b=np.searchsorted(ft,g.exit_ts,side="right")
    g=g[g.why=="signal"]; a=np.searchsorted(ft,g.entry_ts,side="right"); b=np.searchsorted(ft,g.exit_ts,side="right")
    s=g.side.to_numpy(); sl=.0002*g.slip_mult.to_numpy()
    e=k.open.reindex(g.entry_ts).to_numpy()*(1+s*sl); x=k.open.reindex(g.exit_ts).to_numpy()*(1-s*sl)
    r=(s*(x-e)-.0005*(e+x)-s*(cum[b]-cum[a]))/e/1.0005
    d=np.abs(r-g.ret.to_numpy()); mx=max(mx,d.max()); n+=len(g)
print("dihitung ulang",n,"selisih maks",mx)
o=t[(t.slip_mult==1)&(t.entry_ts>="2025-01-01")]
rng=np.random.default_rng(1)
for tf in("1h","4h"):
  for s,g in o[o.tf==tf].groupby("strategy"):
    d=g.groupby(g.entry_ts.dt.strftime("%G-%V")).ret.agg(["sum","count"]).to_numpy()
    i=rng.integers(0,len(d),(4000,len(d))); q=np.percentile(d[i,0].sum(1)/d[i,1].sum(1),[2.5,97.5])*1e4
    print(tf,s,"kotor",round(g.gross.mean()*1e4,1),"funding",round(g.funding.mean()*1e4,1),"bersih",round(g.ret.mean()*1e4,1),"CI95",q.round(1),"long",round(g[g.side==1].ret.mean()*1e4,1),"short",round(g[g.side==-1].ret.mean()*1e4,1))
