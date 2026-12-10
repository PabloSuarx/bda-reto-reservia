"""Put the company database in its state at the end of November."""
from __future__ import annotations

import json
import sys
import time

import psycopg

from company.generator import RELEASE, generate
from lib.connection import pg

SCHEMA = """
create table if not exists users (
    id          int primary key,
    email       text not null,
    plan        text not null,
    signup_date date not null
);
create table if not exists events (
    id         bigserial primary key,
    user_id    int not null references users(id),
    event_type text not null,
    ts         timestamptz not null,
    payload    jsonb not null
);
"""


def connect(attempts: int = 30):
    for _ in range(attempts):
        try:
            return pg()
        except psycopg.OperationalError:
            time.sleep(2)
    raise SystemExit("Cannot connect to Postgres.")


def insert_events(con, events) -> None:
    with con.cursor() as cur, cur.copy("copy events (user_id, event_type, ts, payload) from stdin") as copy:
        for ts, uid, event_type, payload in events:
            copy.write_row((uid, event_type, ts, json.dumps(payload)))


def main() -> None:
    con = connect()
    if "--reset" in sys.argv:
        con.execute("drop table if exists events; drop table if exists users;")
    con.execute(SCHEMA)
    if con.execute("select count(*) from users").fetchone()[0]:
        print("The company is already running. (make reset to start from zero)")
        return
    users, events = generate()
    with con.cursor() as cur:
        cur.executemany("insert into users values (%s, %s, %s, %s)", users)
    insert_events(con, [e for e in events if e[0] < RELEASE])
    con.commit()
    print(f"Reservia is ready: {len(users)} users and data until 30 November.")


if __name__ == "__main__":
    main()
