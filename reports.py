def export_results(df):
    return df[['transaction_id','risk_score']].sort_values('transaction_id').to_csv(index=False).encode("utf-8-sig")

def account_report(df, account):
    return df[(df.sender_account==account)|(df.receiver_account==account)].sort_values('risk_score',ascending=False)
