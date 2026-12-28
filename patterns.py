"""Chronological transfer paths with bounded work for dense uploads."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import timedelta
from functools import lru_cache


class TimeIndex:
    def __init__(self, rows):
        self.outgoing = defaultdict(list)
        for row in rows:
            self.outgoing[row.sender_account].append(row)
        self.axis = {k: [r.timestamp for r in v] for k, v in self.outgoing.items()}
        self.work = 0

    def count(self, n):
        self.work += n
        if self.work > 450_000:
            raise ValueError("dense")

    def edges(self, account, start, end, inclusive=False):
        axis = self.axis.get(account, ())
        if not axis:
            return []
        left = (bisect_left if inclusive else bisect_right)(axis, start)
        right = bisect_right(axis, end)
        self.count(right - left)
        return self.outgoing[account][left:right]


def detect_patterns(df):
    rows = list(df.itertuples(index=False))
    index = TimeIndex(rows)
    chains, diamonds, transit = set(), set(), set()
    examples = {}
    one_hour = timedelta(hours=1)

    @lru_cache(maxsize=None)
    def next_edges(r):
        return [
            s
            for s in index.edges(
                r.receiver_account, r.timestamp, r.timestamp + one_hour
            )
            if 0.8 <= s.amount / r.amount <= 1.05
        ]

    def keep(k, ids):
        if len(examples) >= 4000 or len(ids) > 100:
            raise ValueError("dense")
        examples[(k, ids)] = None

    for r in rows:
        for s in next_edges(r):
            transit.update([r.transaction_id, s.transaction_id])
            index.count(len(next_edges(s)))
            for t in next_edges(s):
                if (
                    len(
                        {
                            r.sender_account,
                            r.receiver_account,
                            s.receiver_account,
                            t.receiver_account,
                        }
                    )
                    != 4
                ):
                    continue
                ids = (r.transaction_id, s.transaction_id, t.transaction_id)
                chains.update(ids)
                keep("Chain", ids)
    for source, edges in index.outgoing.items():
        if len(edges) < 2:
            continue
        for first in edges:
            branches = index.edges(
                source, first.timestamp, first.timestamp + timedelta(minutes=30), True
            )
            if len(branches) < 2:
                continue
            targets = defaultdict(dict)
            for r in branches:
                if source == r.receiver_account:
                    continue
                index.count(len(next_edges(r)))
                for s in next_edges(r):
                    if s.receiver_account not in {source, r.receiver_account}:
                        targets[s.receiver_account].setdefault(
                            r.receiver_account, (r, s)
                        )
            for paths in targets.values():
                if len(paths) < 2:
                    continue
                ids = tuple(x.transaction_id for pair in paths.values() for x in pair)
                diamonds.update(ids)
                keep("Diamond", ids)
    next_edges.cache_clear()
    return chains, diamonds, transit, list(examples)
