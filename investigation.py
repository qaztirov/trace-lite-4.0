import networkx as nx

def communities(df):
    g=nx.Graph()
    for r in df.itertuples(index=False):
        if g.has_edge(r.sender_account,r.receiver_account): g[r.sender_account][r.receiver_account]['weight']+=1
        else: g.add_edge(r.sender_account,r.receiver_account,weight=1)
    if not g.number_of_edges(): return []
    return sorted(nx.algorithms.community.louvain_communities(g,seed=42),key=len,reverse=True)

def summary(df, account):
    rows=df[(df.sender_account==account)|(df.receiver_account==account)]
    top=rows.sort_values('risk_score',ascending=False).iloc[0]
    return f'Счёт {account}: {len(rows)} связанных операций, из них {int((rows.risk_score>=70).sum())} высокого риска. Максимальная оценка {top.risk_score}/100 (операция {top.transaction_id}). Причины: {top.reasons}. Рекомендуется проверить происхождение средств и назначение переводов. Это автоматическая справка по правилам, не заключение о мошенничестве.'
