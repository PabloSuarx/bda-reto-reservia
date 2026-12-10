"""Challenge 1 · Know the database.

Run:  python -m challenges.challenge1_explore
When you have the answers, write them in answers.json.
"""
from lib.connection import query


def main() -> None:
    # Starting point: which tables exist.
    print(query("select table_name from information_schema.tables where table_schema = 'public'"))
    # TODO: explore. query("select ...") gives you a polars DataFrame.
    print("Users:", query("SELECT COUNT(*) FROM users"))

    print("Plan types", query("SELECT DISTINCT plan FROM users"))

    print("First event:", query("SELECT * FROM events LIMIT 1"))

if __name__ == "__main__":
    main()


# Events are in UTC, so perhaps not in the timezone of the actual event.
# Payload is saved as a string, it is a json/dictinary by the look of it