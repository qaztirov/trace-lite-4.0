import networkx as nx


def communities(df):
    g = nx.Graph()
    for r in df.itertuples(index=False):
        if g.has_edge(r.sender_account, r.receiver_account):
            g[r.sender_account][r.receiver_account]["weight"] += 1
        else:
            g.add_edge(r.sender_account, r.receiver_account, weight=1)
    if not g.number_of_edges():
        return []
    return sorted(
        nx.algorithms.community.louvain_communities(g, seed=42), key=len, reverse=True
    )
