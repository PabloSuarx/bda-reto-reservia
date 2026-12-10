"""The product team releases version 4.0.0 of the app: the December events arrive."""
from __future__ import annotations

from company.generator import RELEASE, generate
from company.seed import connect, insert_events


def main() -> None:
    con = connect()
    if con.execute("select count(*) from events where ts >= %s", (RELEASE,)).fetchone()[0]:
        print("Version 4.0.0 is already released.")
        return
    _, events = generate()
    new = [e for e in events if e[0] >= RELEASE]
    insert_events(con, new)
    con.commit()
    print(f"Version 4.0.0 released. {len(new)} new events arrived.")


if __name__ == "__main__":
    main()
