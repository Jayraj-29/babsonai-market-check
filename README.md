# BabsonAI Market Check

## The Plan

**Who will use it.** BabsonAI Labs is the 25-person AI consulting startup from my database project. A project lead there decides whether to take on a new client idea and how to staff it. The person outside this course trying it plays that project lead.

**What they choose or type, and what they see.** They type one sentence describing a possible new project, such as *"A chatbot that reads customer contracts and flags risky clauses, using an LLM, budget around $150,000."* They see: the project category an AI step read from that sentence (`LLM app`, `data pipeline` or `internal tool`), a table of BabsonAI's own past and current projects in that category with their budget, amount spent and team roster, and a chart of today's most-starred real open-source tools for that category, so they can see what similar work has cost before and which tools to look at.

**Which table holds real data, and where it comes from.** A new table, `frameworks`, holds one row per real open-source AI/developer tool on GitHub: its real star count, open issue count, language and last-push date. `db/fetch_frameworks.py` downloads it from GitHub's public REST API (`https://api.github.com/repos/{owner}/{repo}`), no key needed, for 14 repositories I picked by hand to cover the three project categories. I opened a few of the real repo pages on github.com myself and compared their star counts to what the script fetched before trusting it.

**Which tables the answer comes from, and how they connect.** `projects`, `assignments` and `people` join on `assignments.project_id = projects.project_id` and `assignments.person_id = people.person_id`, filtered by `projects.category`, to list each past project of that category with who worked on it, their role and their hours per week. `frameworks` is queried separately, filtered by the same category, for the chart.

**What the AI step does.** The user's sentence is free text, but `projects.category` only allows three fixed values. The AI step reads the sentence and replies with exactly one of those three labels (the "choosing a category" pattern from notebook 9), which becomes the `?` parameter for both queries above. If nothing matches, the product says so instead of guessing.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
