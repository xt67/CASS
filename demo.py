"""Public, self-contained SQL examples using the CASS product schema."""
from contextlib import closing
import sqlite3

import streamlit as st

import json
import re
import urllib.error
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta/"


def generate(key, prompt):
    """Use a Flash model available to this key. Never cache credentials or responses."""
    def request(path, data=None):
        req = urllib.request.Request(API + path, data=data, headers={
            "x-goog-api-key": key, "Content-Type": "application/json"
        })
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)

    models = request("models?pageSize=1000").get("models", [])
    flash = [m["name"] for m in models
             if "generateContent" in m.get("supportedGenerationMethods", [])
             and re.fullmatch(r"models/gemini-[0-9.]+-flash(-lite)?", m["name"])]
    if not flash:
        raise ValueError("No supported Flash model")
    model = max(flash, key=lambda n: (n.endswith("flash"), n))
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    response = request(model + ":generateContent", json.dumps(body).encode())
    parts = response["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    return re.sub(r"^\x60{3}(?:sql)?\s*|\s*\x60{3}$", "", text, flags=re.I).strip()


def authorize(action, table, column, database, trigger):
    allowed = (action == sqlite3.SQLITE_SELECT or
               (action == sqlite3.SQLITE_READ and table == "products") or
               (action == sqlite3.SQLITE_FUNCTION and column in {
                   "sum", "min", "max", "avg", "count", "lower", "upper", "round", "like", "abs"
               }))
    return sqlite3.SQLITE_OK if allowed else sqlite3.SQLITE_DENY


def clear():
    for name in ("api_key", "question", "generated"):
        st.session_state.pop(name, None)


st.set_page_config(page_title="CASS · Gemini SQL", page_icon="🔎", layout="wide")
st.caption("CASS   /   GEMINI + SQL")
st.title("Ask the inventory")
st.write("Explore six fictional products. Ask Gemini in plain English or try a sample query without a key.")
with st.sidebar:
    st.header("Connect Gemini")
    st.markdown("[Get a key in Google AI Studio](https://aistudio.google.com/apikey)")
    st.caption("The app server uses your key for this session. Google receives your question and the table schema. API quotas and charges may apply. Avoid sensitive data.")
    key = st.text_input("Gemini API key", type="password", key="api_key", autocomplete="off").strip()
    st.button("Clear key and question", on_click=clear)
    st.code("products\n  name            TEXT\n  price           USD\n  stock_quantity  INTEGER")

with st.form("ask"):
    question = st.text_input("Your question", placeholder="Which three products have the highest inventory value?", key="question", max_chars=500)
    submit = st.form_submit_button("Ask Gemini", type="primary")
if submit:
    st.session_state.pop("generated", None)
    if not key or not question.strip():
        st.warning("Enter your Gemini API key in the sidebar and type a question.")
    elif not re.fullmatch(r"[A-Za-z0-9_-]{20,200}", key):
        st.warning("Check the API key format and try again.")
    else:
        try:
            with st.spinner("Generating SQL…"):
                query = generate(key, "Return one SQLite SELECT only, no markdown. Table products(name TEXT, price INTEGER in USD, stock_quantity INTEGER). Inventory value is price * stock_quantity. Return UNSUPPORTED for unrelated requests. Question: " + question)
            if len(query) <= 2000 and re.match(r"SELECT\b", query, re.I):
                st.session_state.generated = query
            else:
                st.warning("Try asking about product names, prices or stock levels.")
        except urllib.error.HTTPError as exc:
            st.error({400: "Check your API key and question.", 401: "Check your API key.", 403: "Check Gemini API permissions.", 429: "Gemini quota reached. Try again later."}.get(exc.code, "Gemini is unavailable. Please retry."))
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            st.error("Could not get a response. Check your key and Gemini Flash access, then retry.")

PRODUCTS = [
    ("Desk lamp", 28, 7), ("Notebook", 5, 24), ("USB hub", 35, 3),
    ("Keyboard", 60, 9), ("Headphones", 45, 0), ("Mouse", 18, 15),
]
QUESTIONS = {
    "Which products need restocking?": (
        "SELECT name, stock_quantity AS units\nFROM products\nWHERE stock_quantity < ?\nORDER BY units, name",
        "Only items below the selected threshold appear here.",
    ),
    "Which products hold the most inventory value?": (
        "SELECT name, price * stock_quantity AS value_usd\nFROM products\nORDER BY value_usd DESC, name",
        "Inventory value uses the listed price multiplied by units in stock.",
    ),
    "What is currently sold out?": (
        "SELECT name, price AS price_usd\nFROM products\nWHERE stock_quantity = 0\nORDER BY name",
        "These products have no units left.",
    ),
}
generated = st.session_state.get("generated")
if generated and st.button("Back to samples"):
    st.session_state.pop("generated", None)
    st.rerun()
left, right = st.columns(2, gap="large")
with left:
    params = ()
    if generated:
        st.subheader("Gemini SQL")
        sql, note = generated, "Check the generated query against your question."
    else:
        example = st.radio("Sample questions", list(QUESTIONS))
        sql, note = QUESTIONS[example]
        if "?" in sql:
            params = (st.slider("Restock below this many units", 1, 25, 5),)
    st.code(sql, language="sql")
    if params:
        st.caption(f"Bound parameter · {params[0]} units")

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE products (name TEXT, price INTEGER, stock_quantity INTEGER)")
    db.executemany("INSERT INTO products VALUES (?, ?, ?)", PRODUCTS)
    db.execute("PRAGMA query_only = ON")
    db.row_factory = sqlite3.Row
    db.set_authorizer(authorize)
    db.set_progress_handler(lambda: 1, 50000)
    try:
        results = [dict(row) for row in db.execute(sql, params).fetchmany(100)]
    except sqlite3.Error:
        st.warning("This query could not run on the sample table. Try a simpler question.")
        st.stop()
    with right:
        st.subheader("Query results")
        st.write(note)
        st.dataframe(results, hide_index=True)
        if not generated and len(results) > 1:
            st.bar_chart(results, x="name", y=list(results[0])[1], height=210)
    with st.expander("Inspect the six sample products"):
        st.table([dict(row) for row in db.execute("SELECT * FROM products ORDER BY name")])

st.link_button("Run CASS locally ↗", "https://github.com/xt67/CASS#readme")
