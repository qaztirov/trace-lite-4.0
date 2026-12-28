from collections import defaultdict
from datetime import timedelta

def detect_patterns(df):
    rows = list(df.itertuples(index=False))
    outgoing = defaultdict(list)
    for r in rows: outgoing[r.sender_account].append(r)
    chains, diamonds, transit = set(), set(), set()
    examples = []
    def next_edges(r):
        return [s for s in outgoing[r.receiver_account] if timedelta(0)<s.timestamp-r.timestamp<=timedelta(hours=1) and .8<=s.amount/r.amount<=1.05]
    for r in rows:
        for s in next_edges(r):
            transit.update([r.transaction_id,s.transaction_id])
            for t in next_edges(s):
                if len({r.sender_account,r.receiver_account,s.receiver_account,t.receiver_account})!=4: continue
                ids=(r.transaction_id,s.transaction_id,t.transaction_id)
                chains.update(ids)
                examples.append(('Chain',ids))
    # Split into distinct intermediaries, then merge at a common destination.
    for source, edges in outgoing.items():
        for first in edges:
            branches=[r for r in edges if timedelta(0)<=r.timestamp-first.timestamp<=timedelta(minutes=30)]
            targets=defaultdict(dict)
            for r in branches:
                for s in next_edges(r):
                    if s.receiver_account not in {source,r.receiver_account}:
                        targets[s.receiver_account].setdefault(r.receiver_account,(r,s))
            for dest, paths in targets.items():
                if len(paths)<2: continue
                pairs=list(paths.values())
                ids=tuple(x.transaction_id for pair in pairs for x in pair)
                diamonds.update(ids)
                examples.append(('Diamond',ids))
    return chains, diamonds, transit, list(dict.fromkeys(examples))
