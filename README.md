# BabsonAI Market Check

## The Plan

**Who will use it.** BabsonAI Labs is the 25-person AI consulting startup from my database project. A project lead there decides whether to take on a new client idea and how to staff it. The person outside this course trying it plays that project lead.

**What they choose or type, and what they see.** They type one sentence describing a possible new project, such as *"A chatbot that reads customer contracts and flags risky clauses, using an LLM, budget around $150,000."* They see: the project category an AI step read from that sentence (`LLM app`, `data pipeline` or `internal tool`), a table of BabsonAI's own past and current projects in that category with their budget, amount spent and team roster, and a chart of today's most-starred real open-source tools for that category, so they can see what similar work has cost before and which tools to look at.

**Which table holds real data, and where it comes from.** A new table, `frameworks`, holds one row per real open-source AI/developer tool on GitHub: its real star count, open issue count, language and last-push date. `db/fetch_frameworks.py` downloads it from GitHub's public REST API (`https://api.github.com/repos/{owner}/{repo}`), no key needed, for 14 repositories I picked by hand to cover the three project categories. I opened a few of the real repo pages on github.com myself and compared their star counts to what the script fetched before trusting it.

**Which tables the answer comes from, and how they connect.** `projects`, `assignments` and `people` join on `assignments.project_id = projects.project_id` and `assignments.person_id = people.person_id`, filtered by `projects.category`, to list each past project of that category with who worked on it, their role and their hours per week. `frameworks` is queried separately, filtered by the same category, for the chart.

**What the AI step does.** The user's sentence is free text, but `projects.category` only allows three fixed values. The AI step reads the sentence and replies with exactly one of those three labels (the "choosing a category" pattern from notebook 9), which becomes the `?` parameter for both queries above. If nothing matches, the product says so instead of guessing.

## How to use it

**Product link:** https://babsonai-market-check.onrender.com (free Render instance; the first open after a quiet period can take up to a minute to wake up)

You can also run it locally:

1. Open this folder in a terminal.
2. `uv sync`
3. Make `.env` in this folder with the line `OPENROUTER_API_KEY=...` (ask the course for the class key). `.gitignore` already keeps it out of commits.
4. `uv run python db/build.py`, which builds `db/database.duckdb`.
5. `uv run marimo run notebooks/market-check.py`, and open the link it prints.

**Walkthrough video:** not recorded yet.

**Who it's for:** a BabsonAI Labs project lead who just heard a new client's idea and wants to know, in one minute, whether BabsonAI has done something like it before, what it cost, and which real tools fit it.

## The person who tried it

My friend Kevin Shah, who is not in this course, tried it. He typed: *"I want to build something related to tech and education."* The AI step classified it as **LLM app**, and the product showed 6 past BabsonAI projects in that category, with 25 staffed rows (people, their role, and hours per week), and budgets ranging from about $93,000 to $458,000.

His feedback: everything else was clear, but he felt there weren't many projects to look through. That's expected for now, since BabsonAI's project history is small (14 projects total); as the firm takes on more real projects, this list grows and the product's answers get richer without any change to how it works.

## How I know these numbers are right

The notebook's "Verification: average budget, checked two ways" section asks the database for the average budget of the AI step's category with SQL, then computes the same average in plain Python with a `for` loop over the same rows (no SQL `AVG`), and compares the two. It runs every time the notebook runs, in [`notebooks/market-check.py`](notebooks/market-check.py:271).

The first version of this check used Python's plain `float` for the loop and disagreed with SQL by $0.01, because turning a `DECIMAL` budget into a `float` loses a sliver of precision that adds up over several rows. Switching the loop to `decimal.Decimal`, the exact type SQL itself uses, made the two agree to the cent. See [the verification question](#the-verification-question) below.

## Your SQL join and your AI step

**The join**, in [`notebooks/market-check.py`](notebooks/market-check.py:179): `projects`, `assignments` and `people` join on `assignments.project_id = projects.project_id` and `assignments.person_id = people.person_id`, filtered to the category the AI step picked. It lists every past BabsonAI project of that category with who worked on it, their role, and their hours per week, so a project lead can see how a similar project was staffed and what it cost. The cell counts the matching projects before the join and the distinct projects still present after it, so an empty join (a category with no staffed projects) is visible rather than silently hidden.

**The AI step**, in [`notebooks/market-check.py`](notebooks/market-check.py:117): `projects.category` only allows three fixed values, but a project lead's sentence is free text. `classify_idea` sends the sentence to DeepSeek through OpenRouter with a system instruction to reply with exactly one of the three labels and nothing else, then checks the reply against the same fixed list before using it. Only a label on that list becomes the query's `?` parameter; anything else returns `None`, and the product says the sentence didn't match a category instead of guessing one.

## The verification question

I tried `classify_idea` (in [`notebooks/market-check.py`](notebooks/market-check.py:124)) on sentences whose category I already knew, including the three category names themselves typed in different ways. For the sentence `"LLM APP"`, the model replied with `"LLM APP"` — the same words back, but in all capitals, not the exact casing `"LLM app"` that `projects.category` uses. I did not accept that as a match: `classify_idea`'s check (`label if label in CATEGORIES else None`) is case-sensitive on purpose, so it correctly returned `None` instead of guessing, and the product told me the sentence didn't match a category rather than silently picking one. I knew this was right because I had already read `db/build.py`'s `CHECK (category IN (...))` and knew the exact three strings the database accepts; the model doesn't see that constraint, only the list of words in the system prompt, so its casing can drift.

## Going further

I added a second view, past the one the main product needs: a finance lead's view of the same category, reusing `project_spend_vs_budget`, the view `db/build.py` already builds by joining `projects` to `expenses`. It shows how much of each similar past project's budget is already spent, so a finance lead can judge whether a new bid of this size tends to run over. See the last section of [`notebooks/market-check.py`](notebooks/market-check.py:303).
