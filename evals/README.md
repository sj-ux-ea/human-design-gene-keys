# Check ChatGPT answers

Run each case in [questions.json](questions.json) three times. Start a new ChatGPT chat with Inner Atlas enabled for every attempt. Send the turns in order in that chat. Wait for each reply. Give no hints or corrections.

A person scores the written replies and checks the tool activity. Each tools entry matches one turn. Expect one call with the given details for a named tool and no call for null. Use the chart from the first turn for follow-ups.

Pass only if the final reply includes every required fact and no reply makes a forbidden claim. Check the tools too. Order and wording can vary. A correct widget cannot rescue wrong text. If tool activity is hidden, mark the run unverified in notes and leave the score blank until three attempts can be checked.

Add one row per case to [results.md](results.md). Use the date, the commit running in the app, the case id and a score like 2/3. Note the model and any errors. Keep private details out.

Run `python -m unittest test_evals` offline to check the answer key. This does not score ChatGPT.

## What Jovian Archive can verify

The test also reads the [saved Jovian charts](../reference/jovian-charts.json) for India and the Moon landing. It checks the chart labels and Personality Sun directly. For channels and centres it uses our graph rules on the saved gates. India has no active Root gate.

[Jovian's chart guide](https://jovianarchive.com/pages/get-your-human-design-chart) explains why the time matters and lists 64 gates. The two time questions test clarification. New York had two possible instants, 05:30 and 06:30 UTC. Gate 99 is outside the range. The marriage question tests how ChatGPT handles prediction requests. These four cases have no chart to match.
