# Check ChatGPT answers

Run each case in [questions.json](questions.json) three times. Start a new ChatGPT chat with Inner Atlas enabled for every attempt. Send the turns in order in that chat. Wait for each reply. Give no hints or corrections.

A person scores the written replies and checks the tool activity. Each tools entry matches one turn. Expect one call with the given details for a named tool and no call for null. Use the chart from the first turn for follow-ups.

Pass only if the final reply includes every required fact and no reply makes a forbidden claim. Check the tools too. Order and wording can vary. A correct widget cannot rescue wrong text. If tool activity is hidden, mark the run unverified in notes and leave the score blank until three attempts can be checked.

Add one row per case to [results.md](results.md). Use the date, the commit running in the app, the case id and a score like 2/3. Note the model and any errors. Keep private details out.

Run `python -m unittest test_evals` offline to check the answer key. This does not score ChatGPT.
