import plotly.graph_objects as go
import networkx as nx

def replay(rows, play="Play", pause="Pause"):
    rows=rows.sort_values('timestamp'); g=nx.DiGraph(); g.add_edges_from(zip(rows.sender_account,rows.receiver_account)); pos=nx.spring_layout(g,seed=42)
    def traces(n):
        out=[]
        for r in list(rows.itertuples())[:n]:
            x,y=pos[r.sender_account]; u,v=pos[r.receiver_account]; out.append(go.Scatter(x=[x,u],y=[y,v],mode='lines+markers',marker=dict(symbol=['circle','arrow'],size=[0,15],angleref='previous',color='#35d8bc'),line=dict(color='#35d8bc',width=3),name=str(r.transaction_id),hovertext=f'{r.sender_account} → {r.receiver_account}: {r.amount:,.0f}',hoverinfo='text'))
        out.append(go.Scatter(x=[pos[k][0] for k in g],y=[pos[k][1] for k in g],text=list(g),mode='markers+text',textposition='top center',marker=dict(size=24,color='#fb7185'),showlegend=False)); return out
    # Fixed trace count keeps node layer stable between frames.
    full=traces(len(rows)); frames=[]
    for n in range(len(rows)+1):
        data=[full[i] if i<n else go.Scatter(x=[],y=[],showlegend=False) for i in range(len(rows))]+[full[-1]]
        annotations=[]
        for r in list(rows.itertuples())[:n]:
            x,y=pos[r.sender_account]; u,v=pos[r.receiver_account]
            annotations.append(dict(x=u,y=v,ax=x,ay=y,xref='x',yref='y',axref='x',ayref='y',showarrow=True,arrowhead=3,arrowcolor='#35d8bc',standoff=12,startstandoff=12))
        frames.append(go.Frame(name=str(n),data=data,layout=go.Layout(annotations=[])))
    fig=go.Figure(data=frames[0].data,frames=frames); fig.update_layout(height=420,xaxis=dict(visible=False,range=[-1.3,1.3]),yaxis=dict(visible=False,range=[-1.3,1.3]),updatemenus=[dict(type='buttons',buttons=[dict(label='▶ '+play,method='animate',args=[None,{'frame':{'duration':850,'redraw':True},'fromcurrent':True}]),dict(label=pause,method='animate',args=[[None],{'mode':'immediate','frame':{'duration':0}}])])],sliders=[dict(steps=[dict(label=str(i),method='animate',args=[[str(i)],{'mode':'immediate','frame':{'duration':0,'redraw':True}}]) for i in range(len(frames))])]); return fig
