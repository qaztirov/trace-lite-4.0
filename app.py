import io
import hashlib
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from data_loader import read_raw, guess, normalize, REQUIRED
from extras import ask, append_block, verify, pdf_report
from replay import replay
from stability import load_ledger, record, local_analysis
import json, os
from risk_engine import analyze
from graph import make_graph
from styles import apply, motion, hero
from navigation import menu
import i18n
from i18n import t, reason
from html import escape
from urllib.error import HTTPError, URLError
from dashboard import overview
from intelligence import passport, simulate
from intelligence_plus import network, geo, live, breakdown
def loc(r,k,e): return {"Русский":r,"Қазақша":k,"English":e}[language]
from reports import export_results, account_report
from investigation import communities, summary

st.set_page_config(page_title='TRACE Lite 4.1',page_icon='🔎',layout='wide')
apply()
with st.sidebar:
    st.markdown('<div class="brand">TRACE Lite / 04.1</div>',unsafe_allow_html=True)
    st.caption('FINANCIAL INTELLIGENCE PLATFORM')
    language=st.selectbox('Language / Тіл / Язык',['Русский','Қазақша','English'])
    i18n.LANG=language
    reduced=st.checkbox(t('Уменьшить анимации'))
    source=st.file_uploader(t('Источник данных'),type=['csv'])
    st.caption(t('По умолчанию — учебный датасет.'))
    pages=['Обзор','Транзакции','Риски','Граф','Расследования','Сообщества','Отчёты','AI Copilot','Audit Ledger']
    translations={'English':['Overview','Transactions','Risks','Network','Investigations','Communities','Reports','AI Copilot','Audit Ledger'],'Қазақша':['Шолу','Транзакциялар','Тәуекелдер','Граф','Тергеулер','Қауымдастықтар','Есептер','AI Copilot','Аудит журналы']}
    tr=dict(zip(pages,translations.get(language,pages)))
    pages.append('Диагностика')
    tr['Диагностика']={'Русский':'Диагностика','Қазақша':'Диагностика','English':'Diagnostics'}[language]
    pages += ['Passport','Simulator']
    tr.update({'Passport':loc('Паспорт счёта','Шот паспорты','Account passport'),'Simulator':loc('Симулятор риска','Тәуекел симуляторы','Risk simulator')})
    tr['Audit Ledger']=loc('Журнал аудита','Аудит журналы','Audit ledger')
    pages += ['Network+','Geo+','Live+','Breakdown+']
    tr.update({'Network+':loc('Сеть PRO','Желі PRO','Network Intelligence'),'Geo+':loc('Геоаналитика','Геоталдау','Geo Intelligence'),'Live+':loc('Мониторинг LIVE','LIVE мониторинг','Live Monitoring'),'Breakdown+':loc('Разбор риска','Тәуекел талдауы','Risk Breakdown')})
    page=menu(pages,tr,language)
    st.caption(t('Только синтетические данные • Human in the loop'))
if not reduced: motion()
@st.cache_data
def process_v41_components(raw,mapping,dayfirst):
    return analyze(normalize(read_raw(raw),mapping,dayfirst))
try:
    raw=source.getvalue() if source else Path(__file__).with_name('transactions.csv').read_bytes()
    preview=read_raw(raw); mapping=guess(preview); dayfirst=False
    if source:
        with st.expander('Smart CSV Import',expanded=any(mapping[k] is None for k in ['timestamp','sender_account','receiver_account','amount'])):
            st.dataframe(preview.head(5))
            options=[None]+list(preview.columns)
            for k in REQUIRED: mapping[k]=st.selectbox(k,options,index=options.index(mapping[k]),format_func=lambda v: '—' if v is None else str(v),key='map_'+k+'_'+hashlib.sha256(raw).hexdigest())
            dayfirst=st.checkbox('Day first (DD/MM/YYYY)')
    df,accounts,patterns=process_v41_components(raw,mapping,dayfirst)
except Exception as e:
    st.error('Не удалось прочитать CSV: '+str(e)); st.stop()
key=hashlib.sha256(raw+str(mapping).encode()+str(dayfirst).encode()).hexdigest()
if st.session_state.get('dataset')!=key:
    st.session_state.dataset=key; st.session_state.review=[]; st.session_state.pop('focus',None)
# Recompute if a stale cached result lacks the new schema.
if 'risk_components' not in df.columns:
    df,accounts,patterns=analyze(normalize(read_raw(raw),mapping,dayfirst))
components = dict(zip(df.transaction_id, df['risk_components'])) if 'risk_components' in df.columns else None
df = df.drop(columns=['risk_components'], errors='ignore')
ids=accounts.account.tolist()
st.session_state.ledger=load_ledger()
def focus(account):
    st.session_state.focus=account; st.session_state.page='Граф'
def table(rows):
    names={'transaction_id':'Операция','timestamp':'Дата и время','sender_account':'Отправитель','receiver_account':'Получатель','amount':'Сумма, ₸','risk_score':'Риск','risk_level':'Уровень','reasons':'Причины','account':'Счёт','channel':'Канал','city':'Город','sender_account_age_days':'Возраст счёта, дни'}
    rows=rows.copy()
    if 'reasons' in rows: rows['reasons']=rows.reasons.map(reason)
    if 'risk_level' in rows: rows['risk_level']=rows.risk_level.map(t)
    st.dataframe(rows.rename(columns={k:t(v) for k,v in names.items()}),use_container_width=True,hide_index=True)
if not st.session_state.get('intro_seen'):
    st.session_state.intro_seen=True
    if not reduced: st.markdown('<div class="trace-intro">TRACE / SYSTEM ONLINE</div>',unsafe_allow_html=True)
hero(t('Журнал аудита') if page=='Audit Ledger' else tr[page],page)
st.info(t('Риск-скор — сигнал для проверки, не доказательство мошенничества. Решение принимает человек.'))
if page=='Обзор': overview(df,accounts,patterns)
elif page=='Транзакции':
    query=st.text_input(t('Поиск по ID операции или счёта')).strip()
    rows=df
    if query: rows=df[df[['transaction_id','sender_account','receiver_account']].apply(lambda c:c.str.contains(query,case=False,regex=False)).any(axis=1)]
    table(rows); st.caption(f'Найдено: {len(rows)}')
elif page=='Риски':
    threshold=st.slider(t('Минимальный риск'),0,100,70)
    rows=df[df.risk_score>=threshold].sort_values('risk_score',ascending=False)
    table(rows[['transaction_id','sender_account','receiver_account','amount','risk_score','risk_level']])
    if not rows.empty:
        tid=st.selectbox(t('Открыть операцию'),rows.transaction_id.tolist())
        r=rows[rows.transaction_id==tid].iloc[0]
        st.metric(t('Риск операции'),f'{r.risk_score}/100'); st.progress(int(r.risk_score))
        for item in r.reasons.split('; '): st.write('• '+reason(item))
        a,b=st.columns(2)
        if a.button(t('Отметить / снять отметку')):
            if tid in st.session_state.review: st.session_state.review.remove(tid)
            else: st.session_state.review.append(tid)
            st.session_state.ledger=record({'dataset':key,'transaction':tid,'marked':tid in st.session_state.review})
        b.button(t('Показать связи'),on_click=focus,args=(r.sender_account,))
        st.caption('Отмечено: '+', '.join(st.session_state.review))
    st.subheader(t('Риск счетов')); table(accounts)
elif page=='Граф':
    account=st.selectbox(t('Счёт'),ids,index=ids.index(st.session_state.focus) if st.session_state.get('focus') in ids else 0)
    depth=st.radio(t('Глубина'),[1,2],horizontal=True)
    st.caption(t('Зелёный 0–39 · Жёлтый 40–69 · Красный 70–100'))
    st.plotly_chart(make_graph(df,accounts,account,depth),use_container_width=True)
    st.write(summary(df,account)); table(account_report(df,account))
elif page=='Расследования':
    if not patterns: st.info(t('Структурных совпадений не найдено.'))
    else:
        idx=st.selectbox(t('Обнаруженная схема'),range(len(patterns)),format_func=lambda i:f'{i+1:02d} · {patterns[i][0]} · {len(patterns[i][1])} операций')
        kind,tids=patterns[idx]; rows=df[df.transaction_id.isin(tids)].sort_values('timestamp')
        a,b,c=st.columns(3); a.metric(t('Тип'),kind); b.metric(t('Операции'),len(rows)); c.metric(t('Длительность, мин'),round((rows.timestamp.max()-rows.timestamp.min()).total_seconds()/60,1))
        st.write({'Diamond':t('Разделение и повторное объединение средств'),'Cycle':t('Возврат средств на исходный счёт'),'Chain':t('Последовательное движение сходных сумм через посредников')}[kind])
        st.plotly_chart(replay(rows,loc('Пуск','Бастау','Play'),loc('Пауза','Кідірту','Pause')),use_container_width=True,key='replay_'+key+str(idx))
        st.subheader(loc('Хронология','Хронология','Timeline'))
        for r in rows.itertuples(): st.write(f'{r.timestamp} · {r.sender_account} → {r.receiver_account} · {r.amount:,.0f} ₸')
        st.plotly_chart(make_graph(rows,accounts,rows.sender_account.iloc[0],depth=len(rows),highlight=tids),use_container_width=True)
        table(rows)
        st.download_button(t('Скачать схему CSV'),rows.to_csv(index=False,sep=';').encode('utf-8-sig'),'pattern.csv','text/csv')
elif page=='Сообщества':
    groups=communities(df)
    st.caption('Louvain: группы по плотности связей. Принадлежность к группе сама по себе не означает риск.')
    if groups:
        i=st.selectbox(t('Группа'),range(len(groups)),format_func=lambda i:f'Группа {i+1} · {len(groups[i])} счетов')
        table(accounts[accounts.account.isin(groups[i])]); st.metric(t('Счетов в группе'),len(groups[i]))
elif page=='Отчёты':
    st.download_button(t('Скачать results.csv для жюри'),export_results(df),'results.csv','text/csv')
    st.download_button(loc('CSV для Excel','Excel үшін CSV','Excel CSV'),df.to_csv(index=False,sep=';').encode('utf-8-sig'),'results_excel.csv','text/csv')
    account=st.selectbox(t('Отчёт по счёту'),ids)
    st.download_button(loc('Скачать PDF','PDF жүктеу','Download PDF'),pdf_report(df,account),'account_report.pdf','application/pdf')
    st.subheader(t('Автоматическая справка')); st.write(summary(df,account))
    st.download_button(t('Скачать отчёт по счёту'),account_report(df,account).to_csv(index=False,sep=';').encode('utf-8-sig'),'account_report.csv','text/csv')
    st.download_button(t('Скачать отмеченные операции'),df[df.transaction_id.isin(st.session_state.review)].to_csv(index=False,sep=';').encode('utf-8-sig'),'review.csv','text/csv')
    st.caption('Ограничения: возможны ложные тревоги при крупных законных переводах; скрытая разметка недоступна; оценка не является вероятностью мошенничества.')

elif page=='AI Copilot':
    st.caption(t('Внешний API: только синтетические или разрешённые данные. Возможна оплата.'))
    mode=st.radio(loc('Режим','Режим','Mode'),['Auto','Offline Analyst','Online AI'],format_func=lambda x: {'Auto':loc('Авто','Авто','Auto'),'Offline Analyst':loc('Локальный аналитик','Жергілікті талдаушы','Offline Analyst'),'Online AI':loc('Онлайн ИИ','Онлайн ЖИ','Online AI')}[x],horizontal=True)
    st.markdown('[Google AI Studio](https://aistudio.google.com/apikey)')
    st.caption(loc('Gemini API: только синтетические или разрешённые данные. Доступ зависит от квоты.','Gemini API: тек синтетикалық немесе рұқсат етілген деректер. Қолжетімділік квотаға байланысты.','Gemini API: synthetic or authorized data only. Availability depends on quota.'))
    api_key=st.text_input('Gemini API key',type='password').strip()
    model=st.text_input(t('Модель'),'gemini-3.5-flash')
    account=st.selectbox(t('Счёт'),ids)
    question=st.text_area(t('Вопрос'),t('Объясни основные признаки риска этого счёта.'))
    consent=st.checkbox(loc('Подтверждаю, что данные синтетические или разрешены к передаче. Разрешаю отправить сводку и вопрос в Google Gemini.','Деректер синтетикалық немесе жіберуге рұқсат етілген. Google Gemini жүйесіне мәлімет пен сұрақ жіберуге келісемін.','I confirm the data is synthetic or authorized for sharing and consent to sending the summary and question to Google Gemini.'),key='gemini_consent_'+key)
    ctx=(key,account,question,language,model,mode,consent,hashlib.sha256(api_key.encode()).hexdigest())
    if st.button(t('Спросить ИИ'),disabled=not question.strip()):
        rows=account_report(df,account)
        answer=None; notice=None
        if mode!='Offline Analyst' and api_key and consent:
            try:
                context={'summary':summary(df,account),'transactions':rows.head(20)[['transaction_id','amount','risk_score','reasons']].to_dict('records')}
                with st.spinner(t('Анализируем…')): answer=ask(api_key,model.strip(),question,context,language)
            except HTTPError as e:
                try: code=json.loads(e.read()).get('error',{}).get('code')
                except Exception: code=None
                notice=f'HTTP {e.code}: '+{400:'Invalid request or key',403:'Access denied',404:'Model unavailable',429:'Quota or rate limit exceeded',503:'Service unavailable'}.get(e.code,'API request rejected')
            except Exception as e: notice='API unavailable: '+type(e).__name__
        elif mode!='Offline Analyst': notice=loc('Онлайн-режим требует ключ и согласие на передачу данных.','Онлайн режимге кілт және деректерді жіберуге келісім қажет.','Online mode requires a key and consent to share data.')
        if answer is None: answer=local_analysis(rows,account,language)
        st.session_state.ai_answer=answer; st.session_state.ai_notice=notice; st.session_state.ai_context=ctx
    if st.session_state.get('ai_context')==ctx:
        if st.session_state.ai_notice: st.warning(st.session_state.ai_notice)
        if st.session_state.ai_answer: st.write(st.session_state.ai_answer)
elif page=='Audit Ledger':
    st.caption({'Русский':'Локальная цепочка SHA-256 в SQLite. Полная перезапись цепочки не обнаруживается независимо.','English':'Local SHA-256 chain in SQLite. Full rewrites cannot be independently detected.','Қазақша':'SQLite ішіндегі SHA-256 тізбегі. Толық қайта жазуды тәуелсіз анықтау мүмкін емес.'}[language])
    chain=st.session_state.ledger
    if st.button(t('Сохранить снимок анализа')):
        try: chain=record({'dataset':key,'transactions':len(df),'high_risk':int((df.risk_score>=70).sum())}); st.session_state.ledger=chain
        except ValueError as e: st.error(str(e))
    st.metric(t('Блоки'),len(chain))
    if not chain: st.info({'Русский':'Журнал пока пуст','English':'Ledger is empty','Қазақша':'Журнал бос'}[language])
    elif verify(chain): st.success(t('Целостность подтверждена'))
    else: st.error(t('Целостность нарушена'))
    for b in chain:
        event=b['event']
        details=' · '.join(f'{escape(str(k))}: {escape(str(v))}' for k,v in event.items() if k!='dataset')
        st.markdown(f"""<div class="ledger-card" style="border:1px solid #38536a;border-radius:14px;padding:18px;background:#142136;overflow-wrap:anywhere"><strong style="color:#35d8bc">#{b['index']:03d}</strong> · {escape(b['utc'])}<p>{details}</p><small>{t('Предыдущий хеш')}: {escape(b['previous'])}<br>{t('Хеш блока')}: {escape(b['hash'])}</small></div>""",unsafe_allow_html=True)
        if b is not chain[-1]: st.markdown('<div style="text-align:center;color:#35d8bc">↓</div>',unsafe_allow_html=True)
    st.download_button(t('Экспорт журнала'),json.dumps(chain,ensure_ascii=False,indent=2),'ledger.json','application/json')

elif page=='Диагностика':
    import sys
    def loc(r,k,e): return {'Русский':r,'Қазақша':k,'English':e}[language]
    st.subheader(loc('Проверка данных','Деректерді тексеру','Data checks'))
    a,b,c=st.columns(3)
    a.metric(loc('Строки','Жолдар','Rows'),len(df))
    b.metric(loc('Повторные ID','Қайталанған ID','Duplicate IDs'),int(df.transaction_id.duplicated().sum()))
    c.metric(loc('Пустые значения','Бос мәндер','Missing values'),int(df.isna().sum().sum()))
    st.write('Python '+sys.version.split()[0]+' · Streamlit '+st.__version__)
    st.write('SHA-256: '+key)
    st.write(loc('Целостность журнала','Журнал тұтастығы','Ledger integrity')+': '+('OK' if verify(st.session_state.ledger) else 'FAIL'))
    st.subheader(loc('Очередь проверки','Тексеру кезегі','Review queue'))
    table(df[df.transaction_id.isin(st.session_state.review)])
    st.download_button(loc('Скачать очередь','Кезекті жүктеу','Download queue'),df[df.transaction_id.isin(st.session_state.review)].to_csv(index=False,sep=';').encode('utf-8-sig'),'review.csv','text/csv')

elif page=='Passport':
    account=st.selectbox(t('Счёт'),ids,key='passport_'+key)
    rows,daily,partners,age,inc,out=passport(df,account)
    st.subheader(account)
    a,b,c,d=st.columns(4)
    a.metric(loc('Входящие','Кіріс','Incoming'),f'{inc:,.0f} ₸')
    b.metric(loc('Исходящие','Шығыс','Outgoing'),f'{out:,.0f} ₸')
    c.metric(loc('Контрагенты','Контрагенттер','Counterparties'),partners)
    d.metric(t('Возраст счёта, дни'),age if age is not None else '—')
    st.metric(loc('Максимальный риск операции','Операцияның ең жоғары тәуекелі','Maximum transaction risk'),int(rows.risk_score.max()))
    st.bar_chart(daily.rename(columns={'in':loc('Входящие','Кіріс','Incoming'),'out':loc('Исходящие','Шығыс','Outgoing')}))
    table(rows)
elif page=='Simulator':
    st.caption(loc('Учебная симуляция: веса не изменяют результаты анализа.','Оқу симуляциясы: салмақтар талдау нәтижесін өзгертпейді.','Illustrative simulation: weights do not change analysis results.'))
    labels=[loc('Цепочка посредников','Делдалдар тізбегі','Transfer chain'),loc('Необычная сумма','Ерекше сома','Unusual amount'),t('Ночная операция')]
    def reset():
        for i,v in enumerate([75,30,10]): st.session_state['sim'+str(i)]=v
    st.button(loc('Восстановить настройки','Баптауларды қалпына келтіру','Reset weights'),on_click=reset)
    weights=[st.slider(label,0,100,v,key='sim'+str(i)) for i,(label,v) in enumerate(zip(labels,[75,30,10]))]
    score=simulate(weights); st.metric(t('Риск'),f'{score}/100'); st.progress(score)

elif page=="Network+": network(df,accounts,ids,key,loc,table)
elif page=="Geo+": geo(df,key,loc,table)
elif page=="Live+": live(df,key,loc,table,reduced)
elif page=="Breakdown+":
    if components is None:
        st.error(loc("Обновите risk_engine.py до версии 4.1.","risk_engine.py файлын 4.1 нұсқасына жаңартыңыз.","Update risk_engine.py to version 4.1."))
    else:
        breakdown(df,components,key,loc,reason)
