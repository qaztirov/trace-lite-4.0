import streamlit as st
from i18n import t, reason
import plotly.express as px

def overview(df, accounts, patterns):
    cols=st.columns(4)
    for c,label,value in zip(cols,['Транзакции','Счета','Объём, ₸','Высокий риск'],[len(df),len(accounts),f'{df.amount.sum():,.0f}',int((df.risk_score>=70).sum())]): c.metric(t(label),value)
    a,b=st.columns(2)
    with a:
        counts=df.risk_level.map(t).value_counts().rename_axis(t('Уровень')).reset_index(name=t('Количество'))
        st.plotly_chart(px.pie(counts,names=t('Уровень'),values=t('Количество'),hole=.72,title=t('Распределение риска'),color=t('Уровень'),color_discrete_map={t('Низкий'):'#35D8BC',t('Средний'):'#F5B942',t('Высокий'):'#FB7185'}),use_container_width=True)
    with b:
        daily=df.assign(day=df.timestamp.dt.date,flag=(df.risk_score>=70).astype(int)).groupby('day').flag.sum().reset_index()
        st.plotly_chart(px.bar(daily,x='day',y='flag',title=t('Операции высокого риска по дням'),labels={'day':t('Дата'),'flag':t('Количество')},color_discrete_sequence=['#FB7185']),use_container_width=True)
    st.subheader(t('Приоритет расследования'))
    display=accounts.head(10).copy(); display['reasons']=display.reasons.map(reason); display['risk_level']=display.risk_level.map(t)
    st.dataframe(display,use_container_width=True,hide_index=True)
    st.caption(f'Обнаружено структурных совпадений: {len(patterns)} (могут пересекаться).')
