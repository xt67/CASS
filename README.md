<h1 align="center">CASS</h1>
<p align="center"><strong>Conversational AI SQL System · Gemini · PostgreSQL · Streamlit</strong></p>
<p align="center"><a href="https://xt67-cass.streamlit.app/"><b>Open CASS ↗</b></a> · <a href="https://aistudio.google.com/apikey">Get a Gemini API key</a></p>

Ask a question in plain English and see the SQL behind the answer. Start with six fictional products in the browser, or run the full application against a PostgreSQL database you control.

![CASS with the Gemini connection panel, sample query and results chart](https://github.com/user-attachments/assets/40f011d6-223c-4241-862d-a83f54febded)

## Ask your first question

1. Open CASS and expand the sidebar. Paste your own **Gemini API key** in the masked field.
2. Ask **“Which three products have the highest inventory value?”** and select **Ask Gemini**.
3. Inspect the generated SQL. Inventory value should multiply price by stock quantity. Compare the results with the six sample rows.
4. Select **Clear key and question** when you finish. You can also explore the preset queries without a key.

## Choose a workspace

| Hosted inventory | Local PostgreSQL app |
| --- | --- |
| SQLite in memory with fictional products | FastAPI, PostgreSQL and a browser client |
| Ask about prices, stock levels and totals | Ask about tables in your configured schema |
| Inspect generated SQL and up to 100 rows | Use a restricted database role and review generated queries |

**Privacy** · The app server uses your key to contact Google. Gemini receives your question and database schema. A local query retry may also include SQL and error details. Use non-sensitive data and check your API quota. The key stays out of URLs and project files.

## Run the inventory locally

```sh
python -m pip install streamlit
python -m streamlit run demo.py
```

<details>
<summary><strong>Set up the PostgreSQL workspace</strong></summary>

Start the sample database with Docker. Set the backend environment variables `CASS_API_KEY` for server authentication and `DATABASE_URL` for a restricted PostgreSQL connection. Keep this server token separate from your Gemini key.

```sh
docker compose up -d postgres
cd backend
python -m pip install -r requirements-test.lock
python -m uvicorn cass.server.app:app --app-dir src --host 127.0.0.1 --port 8001
```

In a second terminal at the repository root, start the browser client.

```sh
cd frontend
npm ci
npm run dev
```

Connect with the CASS server token, then enter your Gemini key above the chat box. Use **Clear key** before leaving a shared computer.

</details>

[Database schema](database/schema.sql) · [Restricted role](database/restricted-role.sql) · [Original project credit](https://github.com/Cat-Communist-Party-CCP/CASS)
