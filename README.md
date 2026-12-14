<h1 align="center">CASS</h1>
<p align="center"><a href="https://xt67-cass.streamlit.app/"><b>Try the SQL walkthrough ↗</b></a></p>

Ask a question in plain English, inspect the SQL that a local model generates and explore the query results.

**Public walkthrough** · Choose from three preset questions about fictional inventory. The demo runs SQL in SQLite. Free-form questions require the local Ollama and PostgreSQL setup below.

![A question and its SQL results in CASS](docs/screenshots/release-query.png)

### Try it locally

Start with the sample database. Review generated queries and use a restricted, read-only database role.

```sh
ollama pull qwen3:4b
docker compose up -d postgres
```

Follow the setup guide below to start the FastAPI backend and frontend in separate terminals. Keep the database and Ollama local.

Original project credit · [Cat Communist Party](https://github.com/Cat-Communist-Party-CCP/CASS)


[Detailed setup and technical notes](https://github.com/xt67/CASS/blob/96e4a728bbfef9da9dc9cde2fee4b4d39295aca9/README.md)
