# Reservia · "Our customers are leaving"

🇪🇸 [Versión en castellano](LEEME.md)

It is Monday morning. You are the new **data engineer** at **Reservia**. Reservia is a booking app with a subscription (mobile and web, approximately 2,000 customers). Reservia has teams in Asia, Europe and America. It is morning in Europe now, and the management team saw a problem at the start of their working day. Thus the task is yours. The management team gives you this message:

> "Our customers are leaving. I want a monthly report of cancellations. You must trust it before you show it to me."

Today you do not install a cluster. You make the path **from raw data to a decision** on real infrastructure. Then you make sure that this path stays correct when the company changes.

⏱ **Time:** 80–100 min · 👤 alone or in pairs · 🐍 Python

---

## 0 · Start (5 min)

**Option A (recommended): GitHub Codespaces.**

1. Click **Fork → Create fork**. You can also click **Use this template → Create a new repository**. A copy from the template does not have the commit history: read the history in the [original repository](https://github.com/RicardoGuzmanVelasco/bda-reto-reservia/commits).
2. In your copy, click **Code → Codespaces → Create codespace**.
3. Wait 1–2 minutes, until you see a terminal with a prompt. **While you wait:** read the commit history of the repository. Then tell the class that you did it, and what you think is interesting or strange in it.
4. Make sure that the setup is complete. In the terminal, run:

   ```bash
   python -m company.seed
   ```

   - If you see `The company is already running.` or `Reservia is ready: …`, the setup is complete.
   - If you see `ModuleNotFoundError`, the setup is not complete. Wait 1 minute and run the command again. If the error stays, open the Command Palette (Ctrl+Shift+P or Cmd+Shift+P), run **Codespaces: View Creation Log**, and tell the teacher.

**Option B: on your computer** (Docker with Compose). Make a fork or a copy from the template, clone it, and then run:

```bash
docker compose up -d
docker compose exec workspace bash
pip install -r requirements.txt && python -m company.seed
```

**While Docker does the setup:** read the commit history of the repository. Then tell the class that you did it, and what you think is interesting or strange in it.

**The environment**

| Service | What it is | How to get access |
|---|---|---|
| `postgres` | The database of the application (the "production" of Reservia) | from Python: `lib.connection` |
| `storage` | Object storage, compatible with S3. It is the data lake. | web console on port **9001** (user `reservia`, password `reservia-secret`) |
| `workspace` | Your terminal, with Python 3.12 and the libraries (`polars`, `psycopg`, `boto3`) | you run all commands here |

**Rules**

- Do your work in `challenges/` and in the answer files.
- Do not change the folder `company/`. It is the company. It is not part of the challenge.
- `lib/connection.py` has the tools that you need:
  - `query("select …")` gives a polars DataFrame.
  - `s3()` gives an S3 client.
  - `upload_parquet(df, bucket, key)` and `read_parquet(bucket, key)` write and read Parquet files.
- `make check` runs all the tests. `make challenge N=3` runs only the tests of challenge 3.
- **The tests tell you when you are done.** When the tests of a challenge pass, that challenge is complete.

---

## Challenge 1 · Know the database (10 min)

Before you change something, look at the data.

1. Find the number of **users**, the **plans**, and the date of the **first event**.
2. Write these values in `answers.json`.
3. Write down **all the things that look strange to you**. You will need this list later.

Run: `python -m challenges.challenge1_explore` · Tests: `make challenge N=1`

<details><summary>Hint</summary>

Look at the columns of the two tables. For `events`, also look at the different values of `event_type` and at the `payload` (JSON as text).
</details>

---

## Challenge 2 · Ingestion: Postgres → object storage as Parquet (20 min)

Do not do analysis on the production database. Your first task is to **copy the data without changes** into the object storage. Use a format that is good for analysis.

Write the function `ingest()` in `challenges/challenge2_ingest.py`. It must make these files:

- `raw/users.parquet`
- `raw/events.parquet`

The bucket `raw` **does not exist yet**. Make it yourself (in the web console or from Python). Then look at the result in the web console.

"Without changes" means: no filters and no corrections. You do these later.

Tests: `make challenge N=2`

<details><summary>Hint</summary>

`s3().create_bucket(Bucket="raw")` makes the bucket. `buckets()` gives the list of buckets. Make sure that the function does not fail when you run it two times: first, look for the bucket.
</details>

---

## Challenge 3 · Data that you can trust, and one metric (25 min)

The management team wants **the monthly churn**. The product team agrees with this definition:

- **Cancellation:** a real customer cancels the subscription.
- **Base** of a month: the real customers who started their subscription *before day 1* of the month, and who did *not* cancel before that day.
- **Churn** of a month = cancellations of the month / base of the month.

Write these functions in `challenges/challenge3_clean.py`:

1. `clean(events, users)`: it gives only the events that you can trust.
2. `monthly_churn(events, users)`: it gives one row for each month, with the columns `month` (`'YYYY-MM'`), `base`, `churned` and `rate`.

Before you calculate a value, **do not trust the data**. In `DEFINITION.md`, write each problem that you find and what you did about it.

Tests: `make challenge N=3`

<details><summary>Hint 1</summary>

An event with "cancel" in its name is not always a cancellation of the subscription.
</details>
<details><summary>Hint 2</summary>

If a value is too round, too high or too good, find the cause.
</details>

---

## Challenge 4 · One command (10 min)

If the report needs five commands in the correct sequence, it is not a report. It is a lost afternoon. In `challenges/challenge4_pipeline.py`, the code already does the ingestion and reads the data. Complete the `TODO`:

**clean → check → churn → save → report**

- Make the bucket `clean`. Save these files in it: `events.parquet` and `monthly_churn.parquet`.
- Write `report.md` with the table of the monthly churn.

(`check` is part of challenge 5. At this time, it does nothing.)

Run: `python -m challenges.challenge4_pipeline` · Tests: `make challenge N=4`

---

## Challenge 5 · Version 4.0 is here (30 min)

It is Tuesday. The product team sends a chat message: *"We released version 4.0 of the app. All is OK, yes?"*

To simulate this, run:

```bash
make release
```

Run your full pipeline again and **read the report**. Think about what the management team will do when they read it. Think about what you will do if you believe it.

Now you have two tasks:

**5a · The guard** (`challenges/challenge5_quality.py`). Write `check(events)`. It receives the clean events.

- If the data is correct, it does nothing.
- If something is wrong, it raises an exception. The message of the exception must **tell what happened**.

Your pipeline must stop with a clear error. It must not publish an incorrect number.

**5b · The repair.** Make the pipeline work again with version 4.0. Do not lose the data from before.

Tests: `make challenge N=5` and `make challenge N=6`.

<details><summary>Hint</summary>

Compare the data before and after 1 December. What changed? For the guard: what can it monitor that warns you today, without false alarms on the older data?
</details>

---

## Close (5 min, as a group)

1. Which problem did you **not see yourself**, without the guard?
2. Which part of this work can you do with a spreadsheet? Which part can you not do?
3. Which decision can the management team make with your report? How much can they trust it?
4. Do some customers leave **without a cancellation**? How do you measure them?

To start again from the first day, run `make reset`.
