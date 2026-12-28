# TRACE Lite 4.1
Upload app.py, extras.py, intelligence_plus.py, risk_engine.py, navigation.py, styles.py to the existing GitHub repository root. Existing Gemini configuration is retained. No new dependencies for the four modules. For a fresh installation use Python 3.11 and requirements.txt (includes a compatible PyArrow pin). Do not upload API keys or ledger databases.

Network: select nodes or use the account selector; Plotly toolbar supports zoom and pan. Geo: city centers only, recognized Kazakhstan cities, unknown cities counted separately. Live: historical CSV replay with precomputed scores, not a real bank connection. Risk Breakdown: actual marginal contributions from the existing top-three rule formula, not probabilities. All modules use the currently normalized CSV. Existing scores are unchanged.

Local: py -3.11 -m venv .venv; then .\.venv\Scripts\python.exe -m pip install -r requirements.txt; then .\.venv\Scripts\python.exe -m streamlit run app.py.
