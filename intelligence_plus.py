import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import streamlit as st
from html import escape

CYAN='#25d9d0'; RED='#ff647c'; GOLD='#f5c65a'; BG='#091416'
def color(r): return RED if r>=70 else GOLD if r>=40 else CYAN
def theme(fig,height=520):
    fig.update_layout(template='plotly_dark',paper_bgcolor=BG,plot_bgcolor=BG,height=height,margin=dict(l=24,r=24,t=35,b=30),font=dict(color='#d9ebef'),showlegend=False)
    return fig

def network(df,accounts,ids,key,L,table):
    a,b,c=st.columns([2,1,1]); root=a.selectbox(L('Центральный счёт','Орталық шот','Central account'),ids,key='net'+key); depth=b.slider(L('Глубина','Тереңдік','Depth'),1,3,1); limit=c.slider(L('Лимит узлов','Түйіндер шегі','Node limit'),20,150,60)
    G=nx.DiGraph()
    for (u,v),g in df.groupby(['sender_account','receiver_account']): G.add_edge(u,v,amount=g.amount.sum(),risk=g.risk_score.max(),count=len(g))
    nodes=list(nx.single_source_shortest_path_length(G.to_undirected(),root,cutoff=depth)); H=G.subgraph(nodes[:limit]); pos=nx.spring_layout(H,seed=42); risks=accounts.set_index('account').risk_score.to_dict()
    st.caption(L('Цвет — максимальный риск операции. Нажмите на узел для просмотра счёта.','Түс — операцияның ең жоғары тәуекелі. Шотты көру үшін түйінді басыңыз.','Color = maximum transaction risk. Select a node to inspect its account.'))
    fig=go.Figure()
    for u,v,d in H.edges(data=True):
        x,y=pos[u]; X,Y=pos[v]; fig.add_annotation(x=X,y=Y,ax=x,ay=y,xref='x',yref='y',axref='x',ayref='y',showarrow=True,arrowhead=3,arrowcolor=color(d['risk']),arrowwidth=1.3,standoff=12,startstandoff=12)
    ns=list(H); fig.add_trace(go.Scatter(x=[pos[n][0] for n in ns],y=[pos[n][1] for n in ns],mode='markers+text',text=ns,textposition='top center',customdata=ns,hovertemplate='%{text}<extra></extra>',marker=dict(size=[30 if n==root else 17 for n in ns],color=[color(risks[n]) for n in ns],line=dict(width=2,color='#e0ffff')))); theme(fig,720); fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
    ev=st.plotly_chart(fig,use_container_width=True,on_select='rerun',selection_mode='points',key='netplot'+key+root+str(depth)+str(limit)); points=ev.selection.points
    selected=points[0].get('customdata',root) if points else root
    if selected not in ns: selected=root
    account=st.selectbox(L('Паспорт узла','Түйін паспорты','Node passport'),ns,index=ns.index(selected),key='node'+key+str(selected)); rows=df[(df.sender_account==account)|(df.receiver_account==account)]
    a,b,c=st.columns(3); a.metric(L('Риск','Тәуекел','Risk'),f'{risks[account]}/100'); b.metric(L('Входящие','Кіріс','Incoming'),f'{rows.loc[rows.receiver_account==account,"amount"].sum():,.0f} ₸'); c.metric(L('Исходящие','Шығыс','Outgoing'),f'{rows.loc[rows.sender_account==account,"amount"].sum():,.0f} ₸'); table(rows)
    st.caption(f'{len(H)} / {len(nodes)} nodes')

CITIES={'алматы':(43.24,76.95),'астана':(51.17,71.43),'шымкент':(42.32,69.59),'караганда':(49.80,73.10),'актобе':(50.28,57.21),'семей':(50.41,80.23),'атырау':(47.11,51.92),'павлодар':(52.29,76.95),'костанай':(53.21,63.63),'тараз':(42.90,71.37),'кызылорда':(44.85,65.51),'актау':(43.65,51.16),'уральск':(51.23,51.37),'усть-каменогорск':(49.95,82.61),'петропавловск':(54.87,69.15),'кокшетау':(53.28,69.39),'туркестан':(43.30,68.25),'талдыкорган':(45.02,78.38),'жезказган':(47.80,67.71)}
for alias,canonical in {'almaty':'алматы','astana':'астана','shymkent':'шымкент','karaganda':'караганда','aktobe':'актобе','semey':'семей','қарағанды':'караганда','ақтөбе':'актобе','қостанай':'костанай','қызылорда':'кызылорда','ақтау':'актау','өскемен':'усть-каменогорск','oral':'уральск','atyrau':'атырау','pavlodar':'павлодар','taraz':'тараз'}.items(): CITIES[alias]=CITIES[canonical]
def geo(df,key,L,table):
    if 'city' not in df: st.info(L('Нет столбца города','Қала бағаны жоқ','No city column')); return
    d=df.copy(); d['coords']=d.city.astype(str).str.strip().str.casefold().map(CITIES); known=d[d.coords.notna()].copy(); st.caption(L('Город операции, не маршрут перевода. Координаты — центры городов.','Операция қаласы, аударым бағыты емес. Координаттар — қала орталығы.','Transaction city, not transfer route. Coordinates are city centers.'))
    a,b,c=st.columns(3); a.metric(L('На карте','Картада','Mapped'),len(known)); b.metric(L('Без координат','Координатсыз','Unmapped'),len(d)-len(known)); c.metric(L('Высокий риск','Жоғары тәуекел','High risk'),int((known.risk_score>=70).sum()))
    if known.empty: st.info(L('Нет известных городов','Белгілі қалалар жоқ','No recognized cities')); return
    known['lat']=known.coords.map(lambda x:x[0]); known['lon']=known.coords.map(lambda x:x[1]); g=known.groupby(['lat','lon']).agg(city=('city','first'),volume=('amount','sum'),count=('amount','size'),risk=('risk_score','max')).reset_index(); fig=go.Figure(go.Scattergeo(lat=g.lat,lon=g.lon,text=[escape(str(x)) for x in g.city],hovertext=[f'{escape(str(r.city))} · {r.count} · {r.volume:,.0f} ₸ · {r.risk}/100' for r in g.itertuples()],hoverinfo='text',mode='markers+text',textposition='top center',marker=dict(size=[12+35*(x/g['count'].max())**.5 for x in g['count']],color=[color(x) for x in g.risk],opacity=.85,line=dict(width=2,color=CYAN)))); theme(fig,650); fig.update_geos(projection_type='mercator',lonaxis_range=[44,90],lataxis_range=[39,57],showland=True,landcolor='#183034',showcountries=True,countrycolor='#5a8889',showocean=True,oceancolor='#08181f',bgcolor=BG); st.plotly_chart(fig,use_container_width=True); city=st.selectbox(L('Город','Қала','City'),sorted(known.city.unique()),key='geo'+key); table(df[df.city==city]); st.caption(L('Неопознанные города','Танылмаған қалалар','Unrecognized cities')+': '+', '.join(map(str,d.loc[d.coords.isna(),'city'].unique()[:20])))

def live(df,key,L,table,reduced):
    st.caption(L('Симуляция исторических операций: оценки рассчитаны заранее на полном CSV. Это не банковский поток.','Тарихи операциялар симуляциясы: бағалар толық CSV бойынша алдын ала есептелген.','Historical replay: scores precomputed on full CSV, not a live bank feed.'))
    rows=df.sort_values('timestamp'); sk='live'+key; speed=st.slider(L('Операций за секунду','Секундына операция','Transactions per second'),1,50,5,key=sk+'speed'); st.session_state.setdefault(sk,0); st.session_state.setdefault(sk+'run',False)
    @st.fragment(run_every=1 if st.session_state[sk+'run'] else None)
    def panel():
        a,b,c=st.columns(3)
        if a.button('▶ '+L('Старт','Бастау','Start'),key=sk+'start'): st.session_state[sk+'run']=True; st.rerun()
        if b.button('Ⅱ '+L('Пауза','Кідіріс','Pause'),key=sk+'pause'): st.session_state[sk+'run']=False; st.rerun()
        if c.button('↺ '+L('Сброс','Қалпына келтіру','Reset'),key=sk+'reset'): st.session_state[sk]=0; st.session_state[sk+'run']=False; st.rerun()
        if st.session_state[sk+'run']: st.session_state[sk]=min(len(rows),st.session_state[sk]+speed)
        n=st.session_state[sk]; seen=rows.iloc[:n]; alerts=seen[seen.risk_score>=70]; st.progress(n/max(1,len(rows))); a,b,c=st.columns(3); a.metric(L('Обработано','Өңделді','Processed'),f'{n}/{len(rows)}'); b.metric(L('Сигналы','Сигналдар','Alerts'),len(alerts)); c.metric(L('Объём','Көлем','Volume'),f'{seen.amount.sum():,.0f} ₸'); fig=go.Figure(go.Scatter(x=seen.timestamp.tail(100),y=seen.risk_score.tail(100),mode='lines+markers',line=dict(color=CYAN),marker=dict(color=[color(x) for x in seen.risk_score.tail(100)]))); theme(fig,300); fig.update_yaxes(range=[0,100]); st.plotly_chart(fig,use_container_width=True); st.subheader(L('Последние сигналы','Соңғы сигналдар','Latest alerts')); table(alerts.tail(8).iloc[::-1]); st.subheader(L('Поток операций','Операциялар ағыны','Transaction feed')); table(seen.tail(12).iloc[::-1]);
        if n==len(rows) and st.session_state[sk+'run']: st.session_state[sk+'run']=False; st.rerun()
    panel()

def breakdown(df,components,key,L,reason):
    tid=st.selectbox(L('Операция','Операция','Transaction'),df.sort_values('risk_score',ascending=False).transaction_id.tolist(),key='break'+key); r=df[df.transaction_id==tid].iloc[0]; flags=components[tid]; score=0; labels=[]; vals=[]; weights=[]
    for w,label in flags:
        delta=(100-score)*w/100; score+=delta; labels.append(reason(label)); vals.append(delta); weights.append(w)
    fig=go.Figure(go.Indicator(mode='gauge+number',value=r.risk_score,gauge=dict(axis=dict(range=[0,100]),bar=dict(color=color(r.risk_score)),steps=[dict(range=[0,40],color='#123b39'),dict(range=[40,70],color='#4c4023'),dict(range=[70,100],color='#50232d')]))); theme(fig,300); st.plotly_chart(fig,use_container_width=True); st.caption(L('Фактические вклады трёх сильнейших признаков; итог округляется. Это не вероятность мошенничества.','Үш ең күшті белгінің нақты үлесі; нәтиже дөңгелектенеді. Бұл алаяқтық ықтималдығы емес.','Actual contributions of the three strongest signals; total rounded. Not a fraud probability.')); fig=go.Figure(go.Bar(x=vals[::-1],y=labels[::-1],orientation='h',marker_color=CYAN,text=[f'+{v:.2f}' for v in vals[::-1]],textposition='auto')); theme(fig,320); fig.update_yaxes(automargin=True); st.plotly_chart(fig,use_container_width=True); st.dataframe(pd.DataFrame({'Signal':labels,'Weight':weights,'Contribution':vals}),hide_index=True,use_container_width=True); st.write(f'{score:.2f} → {round(score)}/100')
