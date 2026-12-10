"""Challenge 1 · Know the database.

Run:  python -m challenges.challenge1_explore
When you have the answers, write them in answers.json.
"""
from lib.connection import query


def main() -> None:
    # Starting point: which tables exist.
    print(query("select table_name from information_schema.tables where table_schema = 'public'"))
    # TODO: explore. query("select ...") gives you a polars DataFrame.
    print(query("SELECT * FROM users"))

if __name__ == "__main__":
    main()
