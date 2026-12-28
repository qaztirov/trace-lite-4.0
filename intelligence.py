import pandas as pd

def passport(df, account):
    incoming=df[df.receiver_account==account]; outgoing=df[df.sender_account==account]
    rows=df[(df.sender_account==account)|(df.receiver_account==account)]
    partners=(set(incoming.sender_account)|set(outgoing.receiver_account))-{account}
    daily=pd.concat([incoming.groupby(incoming.timestamp.dt.date).amount.sum().rename('in'),outgoing.groupby(outgoing.timestamp.dt.date).amount.sum().rename('out')],axis=1).fillna(0).sort_index()
    age=outgoing.sort_values('timestamp').sender_account_age_days.dropna()
    return rows, daily, len(partners), None if age.empty else int(age.iloc[-1]), incoming.amount.sum(), outgoing.amount.sum()

def simulate(weights):
    score=0
    for w in sorted(weights,reverse=True)[:3]: score+=(100-score)*w/100
    return round(score)
