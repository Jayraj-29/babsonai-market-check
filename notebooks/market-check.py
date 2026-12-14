# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#     "marimo[sql]",
#     "duckdb",
#     "polars",
#     "altair",
#     "anthropic",
#     "python-dotenv",
# ]
# ///
"""BabsonAI Market Check: a product on the BabsonAI Labs database.

A project lead types one sentence describing a possible new client project.
An AI step reads the category out of that sentence, and the product shows
BabsonAI's own past projects of that category and today's real open-source
tools for it.
"""

import marimo

__generated_with = "0.24.2"
app = marimo.App(
    width="medium",
    sql_output="polars",
    app_title="BabsonAI Market Check",
    css_file="custom.css",  # notebooks/custom.css: colors, fonts and the banner's look
    html_head_file="head.html",  # notebooks/head.html: loads the Inter font from Google Fonts
)


@app.cell(hide_code=True)
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _():
    import os

    import altair as alt
    import duckdb
    import polars as pl

    return alt, duckdb, os, pl


@app.cell(hide_code=True)
def _(mo):
    # mo.Html renders raw HTML, so the <div> below can use the ".hero" style
    # defined in notebooks/custom.css (the gradient banner look).
    mo.Html("""
    <div class="hero">
      <h1>🚀 BabsonAI Market Check</h1>
      <p><strong>Who this is for:</strong> a BabsonAI Labs project lead deciding whether to
      take on a new client idea, and how to staff it. Type one sentence describing the idea below.</p>
      <p class="hero-note">⏳ First visit in a while? This free server naps when nobody's using it
      and can take up to a minute to wake up. Please wait rather than reloading.</p>
    </div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ⚙️ Set up the database and the AI client

    `ask` opens `db/database.duckdb` read-only, runs one query, and closes it again, the same pattern `db/build.py` uses. The next cell reads `.env` and makes the client that sends requests to OpenRouter.
    """)
    return


@app.cell
def _(duckdb, mo):
    _database = mo.notebook_dir().parent / "db" / "database.duckdb"
    mo.stop(
        not _database.exists(),
        "Run `uv run python db/build.py` first, to build db/database.duckdb.",
    )

    def ask(sql, params=None):
        with duckdb.connect(_database, read_only=True) as _con:
            return _con.sql(sql, params=params).pl()

    return (ask,)


@app.cell
def _(mo, os):
    _env_file = mo.notebook_dir().parent / ".env"
    _gitignore = mo.notebook_dir().parent / ".gitignore"
    mo.stop(
        not _gitignore.exists() or ".env" not in _gitignore.read_text().split(),
        "Add the line .env to .gitignore in the root folder and commit it.",
    )
    if _env_file.exists():
        from dotenv import load_dotenv

        load_dotenv(_env_file, override=True)
    # On a host like Render, OPENROUTER_API_KEY is set directly as an
    # environment variable instead of through a committed .env file.
    mo.stop(
        not os.environ.get("OPENROUTER_API_KEY"),
        "Make .env in the root folder with OPENROUTER_API_KEY=... in it, "
        "or set OPENROUTER_API_KEY as an environment variable.",
    )
    import anthropic

    # DeepSeek's model, reached through OpenRouter, the course's AI step pattern.
    MODEL = "deepseek/deepseek-v4.1-flash-1017"
    client = anthropic.Anthropic(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url="https://openrouter.ai/api",
    )
    return MODEL, client


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🤖 The AI step: choosing a category

    `projects.category` only allows three values: `LLM app`, `data pipeline` and `internal tool`. A project lead's sentence is free text, so the model's only job is to read it and reply with exactly one of those three labels. The code never lets the model's own words reach a query: the label is checked against `CATEGORIES` first, and only a label on that list becomes the `?` parameter below. If the reply matches nothing, `classify_idea` returns `None` and the product says so instead of guessing.
    """)
    return


@app.cell
def _(MODEL, client):
    CATEGORIES = ["LLM app", "data pipeline", "internal tool"]

    def text_of(model_reply):
        # The reply is a list of blocks; join the text blocks into one string.
        return "".join(block.text for block in model_reply.content if block.type == "text")

    def classify_idea(sentence):
        model_reply = client.messages.create(
            model=MODEL,
            max_tokens=50,
            thinking={"type": "disabled"},  # picking a label needs no reasoning
            system=(
                "Read what a project lead wrote about a possible new client project. "
                "Reply with exactly one of these labels and nothing else: " + ", ".join(CATEGORIES)
            ),
            messages=[{"role": "user", "content": sentence}],
        )
        label = text_of(model_reply).strip().strip(".")
        return label if label in CATEGORIES else None

    return CATEGORIES, classify_idea


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 💡 Type a project idea
    """)
    return


@app.cell
def _(mo):
    idea_box = mo.ui.text(
        placeholder="A chatbot that reads customer contracts and flags risky clauses, using an LLM.",
        label="Describe the new project idea:",
        full_width=True,
    )
    # The grey text above is only a placeholder hint, not a real value, so
    # this line makes sure a first-time tester knows to type over it.
    mo.vstack([idea_box, mo.md("*Replace the example with your own sentence, then click outside the box or press Tab.*")])
    return (idea_box,)


@app.cell
def _(classify_idea, idea_box, mo):
    # mo.callout boxes just add a colored, titled card around the text.
    mo.stop(not idea_box.value, mo.callout(mo.md("Type a sentence above to see a category."), kind="neutral"))
    # mo.status.spinner shows a spinner in the output while the indented
    # block runs, so the page doesn't look frozen during the AI call.
    with mo.status.spinner(title="Reading your idea and choosing a category..."):
        category = classify_idea(idea_box.value)
    mo.stop(
        category is None,
        mo.callout(
            mo.md(f"The model's reply did not match a known category: `{idea_box.value}`. Try rephrasing."),
            kind="warn",
        ),
    )
    mo.callout(mo.md(f"**AI step's category:** `{category}`"), kind="success", title="Category chosen")
    return (category,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔗 The join: past BabsonAI projects of this category

    `projects`, `assignments` and `people` join on `assignments.project_id = projects.project_id` and `assignments.person_id = people.person_id`, filtered by the category the AI step picked. One row here is one person on one project of that category, with their role and hours per week, so the project lead sees who it would take to staff a similar project and what it tended to cost.
    """)
    return


@app.cell
def _(ask, category, mo):
    mo.stop(category is None)
    _before = ask("SELECT count(*) AS n FROM projects WHERE category = ?", [category]).item()
    similar_projects = ask(
        """
        SELECT
            p.project_id,
            p.name,
            p.status,
            p.budget,
            per.first_name || ' ' || per.last_name AS team_member,
            a.role,
            a.hours_per_week
        FROM projects AS p
        JOIN assignments AS a ON a.project_id = p.project_id
        JOIN people AS per ON per.person_id = a.person_id
        WHERE p.category = ?
        ORDER BY p.project_id, a.role
        """,
        [category],
    )
    _after = similar_projects["project_id"].n_unique()
    mo.callout(
        mo.md(
            f"{_before} projects of category `{category}` before the join, "
            f"{_after} of them still appear after joining to `assignments` and `people` "
            f"(a project with nobody assigned yet would disappear)."
        ),
        kind="info",
    )
    return (similar_projects,)


@app.cell
def _(similar_projects):
    similar_projects
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🛠️ Real tools for this category

    `frameworks` holds real GitHub data `db/fetch_frameworks.py` downloaded (see `README.md` for the date). Filtering it by the same category shows today's most-starred open-source tools a team could build on.
    """)
    return


@app.cell
def _(ask, category, mo):
    mo.stop(category is None)
    frameworks_for_category = ask(
        "SELECT name, stars, open_issues, language, url FROM frameworks WHERE category = ? ORDER BY stars DESC",
        [category],
    )
    frameworks_for_category
    return (frameworks_for_category,)


@app.cell
def _(alt, frameworks_for_category, mo):
    frameworks_chart = mo.ui.altair_chart(
        frameworks_for_category.plot.bar(
            y=alt.Y("name", sort="-x", title="Tool"),
            x=alt.X("stars", title="GitHub stars"),
        ).properties(title="Real open-source tools for this category, by stars")
    )
    frameworks_chart
    return


@app.cell(hide_code=True)
def _(mo):
    mo.callout(
        mo.md(r"""
        ## 📈 What this means for the business

        The project lead can compare the typical budget and team of BabsonAI's past projects in this category with what it staffed last time, and see which real tools other teams already trust for this kind of work, before committing to a bid or a staffing plan.
        """),
        kind="success",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ✅ Verification: average budget, checked two ways

    The SQL query below asks the database for the average budget of projects in the AI step's category. The cell after it computes the same number in plain Python, with a loop over the rows `ask` already returned (no SQL `AVG`), and compares the two.

    **The first version of this check used plain `float` arithmetic and disagreed with SQL by $0.01**, because converting a `DECIMAL` budget to a Python `float` loses a tiny amount of precision, and that loss adds up over several rows. The loop below uses `decimal.Decimal` instead, which keeps the exact value, so it now agrees with SQL to the cent.
    """)
    return


@app.cell
def _(ask, category, mo):
    mo.stop(category is None)
    sql_average_budget = ask(
        "SELECT round(avg(budget), 2) AS average_budget FROM projects WHERE category = ?",
        [category],
    ).item()
    sql_average_budget
    return (sql_average_budget,)


@app.cell
def _(ask, category, mo, sql_average_budget):
    mo.stop(category is None)
    from decimal import ROUND_HALF_UP, Decimal

    _budgets = ask("SELECT budget FROM projects WHERE category = ?", [category])["budget"]
    _total = Decimal("0")
    _count = 0
    for _budget in _budgets:
        # str() first, so Decimal reads the exact decimal digits, not a float.
        _total = _total + Decimal(str(_budget))
        _count = _count + 1
    python_average_budget = (_total / _count).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if _count else None
    _agree = _count and python_average_budget == Decimal(str(sql_average_budget))
    mo.callout(
        mo.md(
            f"SQL says `{sql_average_budget}`, a plain Python loop over the same {_count} rows says "
            f"`{python_average_budget}`. {'They agree.' if _agree else 'They DISAGREE — check the query.'}"
        ),
        kind="success" if _agree else "danger",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 📊 Going further: a view for a finance lead

    A project lead is not the only person who cares about this category. A finance lead wants to know how much of the budget BabsonAI's similar past projects have already spent, to judge whether a new bid of this size tends to run over. This reuses `project_spend_vs_budget`, the view `db/build.py` already creates by joining `projects` to `expenses`, filtered by the same category the AI step picked.
    """)
    return


@app.cell
def _(ask, category, mo):
    mo.stop(category is None)
    ask(
        """
        SELECT v.name, v.status, v.budget, v.spent, v.spent_percent
        FROM project_spend_vs_budget AS v
        JOIN projects AS p ON p.project_id = v.project_id
        WHERE p.category = ?
        ORDER BY v.spent_percent DESC
        """,
        [category],
    )
    return


if __name__ == "__main__":
    app.run()
