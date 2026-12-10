"""Reservia simulator. Not part of the challenge: this is "the company"."""
from __future__ import annotations

import random
import uuid
from datetime import date, datetime, timedelta, timezone

UTC = timezone.utc
START = date(2026, 9, 1)
END = date(2026, 12, 31)
RELEASE = datetime(2026, 12, 1, tzinfo=UTC)  # version 4.0.0 goes live
N_USERS, N_QA = 2000, 30
PLANS = ["basic", "plus", "premium"]
REASONS = ["price", "not_used", "other_app", "moved"]
DAILY_RISK = 1 - (1 - 0.06) ** (1 / 30)


def generate():
    rng = random.Random(42)
    users, events = [], []

    def event(uid, day, event_type, reason=None):
        ts = datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(seconds=rng.randrange(86400))
        new_app = ts >= RELEASE
        payload = {
            "event_id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
            "app_version": "4.0.0" if new_app else "3.8.2",
        }
        if event_type == "subscription_cancelled":
            payload["reason"] = reason
            if new_app:
                event_type = "subscription_canceled"
        row = (ts, uid, event_type, payload)
        events.append(row)
        if rng.random() < 0.04:  # the client retries and the event arrives twice
            events.append(row)

    days = [START + timedelta(days=i) for i in range((END - START).days + 1)]
    for uid in range(1, N_USERS + 1):
        if uid <= N_QA:
            email, plan, signup = f"qa{uid:02d}@reservia.test", "premium", date(2026, 1, 15)
        else:
            email = f"customer{uid}@mail.example"
            plan = rng.choices(PLANS, [5, 3, 2])[0]
            if rng.random() < 0.88:
                signup = date(2026, 3, 1) + timedelta(days=rng.randrange(180))
            else:
                signup = START + timedelta(days=rng.randrange(91))
        users.append((uid, email, plan, signup))

        active = True
        for d in days:
            if d < signup or not active:
                continue
            if d == signup and uid > N_QA:
                event(uid, d, "subscription_started")
            if uid <= N_QA:  # automated tests from the QA team
                for _ in range(rng.randrange(0, 12)):
                    event(uid, d, "booking_created")
                if rng.random() < 0.10:
                    event(uid, d, "subscription_cancelled", rng.choice(REASONS))
                continue
            if rng.random() < 0.12:
                event(uid, d, "booking_created")
            if rng.random() < 0.03:
                event(uid, d, "booking_cancelled")
            if rng.random() < DAILY_RISK:
                active = False
                if rng.random() < 0.7:
                    event(uid, d, "subscription_cancelled", rng.choice(REASONS))
                # the other 30 % leave without a cancellation: they just stop coming
    events.sort(key=lambda e: e[0])
    return users, events
