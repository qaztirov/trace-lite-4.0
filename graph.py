import networkx as nx
import plotly.graph_objects as go

def make_graph(df,accounts,account,depth=1,highlight=()):
    G=nx.DiGraph()
    for r in df.itertuples(index=False):
        if G.has_edge(r.sender_account,r.receiver_account):
            G[r.sender_account][r.receiver_account]['amount']+=r.amount
            G[r.sender_account][r.receiver_account]['ids'].append(r.transaction_id)
        else: G.add_edge(r.sender_account,r.receiver_account,amount=r.amount,ids=[r.transaction_id])
    nodes=set(nx.single_source_shortest_path_length(G.to_undirected(),account,cutoff=depth))
    H=G.subgraph(nodes); pos=nx.spring_layout(H,seed=42)
    fig=go.Figure()
    for a,b,d in H.edges(data=True):
        x,y=pos[a]; u,v=pos[b]; color='#ef4444' if set(d['ids']) & set(highlight) else '#8492a6'
        fig.add_annotation(x=u,y=v,ax=x,ay=y,xref='x',yref='y',axref='x',ayref='y',showarrow=True,arrowhead=3,arrowcolor=color,arrowsize=1,arrowwidth=2,standoff=9,startstandoff=9)
        fig.add_trace(go.Scatter(x=[(x+u)/2],y=[(y+v)/2],mode='markers',marker=dict(size=10,opacity=0),hovertext=f'{a} → {b}: {d["amount"]:,.0f} ₸',hoverinfo='text',showlegend=False))
    risks=accounts.set_index('account').risk_score.to_dict()
    fig.add_trace(go.Scatter(x=[pos[n][0] for n in H],y=[pos[n][1] for n in H],mode='markers+text',text=list(H),textposition='top center',hovertext=[f'{n}: {risks[n]}/100' for n in H],hoverinfo='text',marker=dict(size=[32 if n==account else 22 for n in H],color=['#ef4444' if risks[n]>=70 else '#eab308' if risks[n]>=40 else '#22c55e' for n in H]),showlegend=False))
    fig.update_layout(height=420,xaxis=dict(visible=False),yaxis=dict(visible=False),margin=dict(l=10,r=10,t=20,b=10))
    return fig
