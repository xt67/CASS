"""Public, self-contained SQL examples using the CASS product schema."""
from contextlib import closing
import sqlite3

import streamlit as st

st.set_page_config(page_title="CASS · SQL explorer", page_icon="🔎", layout="wide")
st.caption("CASS   /   INTERACTIVE SQL EXPLORER")
st.title("Ask the inventory")
st.write("Choose a question and inspect the SQL behind the answer. This walkthrough uses fixed queries and fictional products in SQLite. The full local app uses Ollama and PostgreSQL.")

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
left, right = st.columns(2, gap="large")
with left:
    question = st.radio("Question", list(QUESTIONS))
    sql, note = QUESTIONS[question]
    params = ()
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
    results = [dict(row) for row in db.execute(sql, params)]
    with right:
        st.subheader("Query results")
        st.write(note)
        st.dataframe(results, hide_index=True)
        if len(results) > 1:
            st.bar_chart(results, x="name", y=list(results[0])[1], height=210)
    with st.expander("Inspect the six sample products"):
        st.table([dict(row) for row in db.execute("SELECT * FROM products ORDER BY name")])

st.link_button("Run CASS locally ↗", "https://github.com/xt67/CASS#readme")
