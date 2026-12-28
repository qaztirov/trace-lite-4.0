import sqlite3,json,os
from pathlib import Path
from extras import append_block,verify
DB=Path(os.getenv('TRACE_LEDGER_PATH',str(Path(__file__).with_name('ledger.sqlite3'))))
def load_ledger():
    with sqlite3.connect(DB) as c:
        c.execute('CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY, block TEXT NOT NULL)')
        return [json.loads(r[0]) for r in c.execute('SELECT block FROM ledger ORDER BY id')]
def record(event):
    with sqlite3.connect(DB) as c:
        c.execute('BEGIN IMMEDIATE')
        c.execute('CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY, block TEXT NOT NULL)')
        chain=[json.loads(r[0]) for r in c.execute('SELECT block FROM ledger ORDER BY id')]
        if not verify(chain): raise ValueError('Ledger integrity failure')
        append_block(chain,event)
        c.execute('INSERT INTO ledger VALUES (?,?)',(chain[-1]['index'],json.dumps(chain[-1],ensure_ascii=False)))
    return chain

def local_analysis(rows,account,language):
    from i18n import reason
    top=rows.iloc[0]; high=int((rows.risk_score>=70).sum())
    labels={'Русский':('Локальный анализ по правилам (не языковая модель)','Счёт','Операции','Высокий риск','Максимальный риск','Причины','Проверьте назначение переводов и связанные счета. Оценка не доказывает мошенничество.'),'English':('Offline rule-based analysis (not a language model)','Account','Transactions','High risk','Maximum risk','Reasons','Review payment purpose and related accounts. Risk is not proof of fraud.'),'Қазақша':('Ережелерге негізделген жергілікті талдау (тілдік модель емес)','Шот','Операциялар','Жоғары тәуекел','Ең жоғары тәуекел','Себептер','Аударым мақсатын және байланысты шоттарды тексеріңіз. Тәуекел алаяқтықты дәлелдемейді.')}[language]
    a,b,c,d,e,f,g=labels
    return f'{a}\n\n{b}: {account}\n\n{c}: {len(rows)} · {d}: {high}\n\n{e}: {top.risk_score}/100 ({top.transaction_id})\n\n{f}: '+reason(top.reasons)+'\n\n'+g
