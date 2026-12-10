"""Challenge 5 · The guard: stop the pipeline before it tells a lie."""
import polars as pl


def check(events: pl.DataFrame) -> None:
    """Receives the clean events, before any calculation.

    If something is wrong, raise an exception. Its message must say WHAT happened.
    If the data is correct, do nothing.
    """
    return None
