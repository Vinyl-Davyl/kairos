"""B1: latest status per shipment from a messy list of scan events.

Run the self-test with:  python3 latest_status.py
"""
from typing import Iterable, NamedTuple


class Event(NamedTuple):
    event_id: str
    shipment_id: str
    status: str
    time: str  # "HH:MM" here; an ISO-8601 timestamp or epoch number works the same way


def latest_status(events: Iterable[Event]) -> dict[str, str]:
    """Return {shipment_id: latest_status}.

    One pass, keeping only the newest event seen so far for each shipment.

    - Duplicates: a duplicate has the same time as the original, so it can never
      beat it. They are harmless and need no separate de-duplication step, which
      means no O(n) "seen IDs" set either.
    - Out of order: we compare timestamps, never list position, so input order
      does not matter.
    - Tie (two different events, same shipment, same time): the one that appears
      later in the list wins (`>=`). In production I would break ties with a
      status rank (delivered > out_for_delivery > in_transit > picked_up) or a
      sequence number from the device.
    """
    newest: dict[str, Event] = {}
    for ev in events:
        current = newest.get(ev.shipment_id)
        if current is None or ev.time >= current.time:
            newest[ev.shipment_id] = ev
    return {sid: ev.status for sid, ev in newest.items()}


if __name__ == "__main__":
    sample = [
        Event("e1", "S1", "picked_up", "09:00"),
        Event("e2", "S1", "in_transit", "11:00"),
        Event("e2", "S1", "in_transit", "11:00"),  # duplicate
        Event("e3", "S2", "picked_up", "10:00"),
        Event("e4", "S1", "delivered", "15:00"),
    ]
    assert latest_status(sample) == {"S1": "delivered", "S2": "picked_up"}
    # order must not matter
    assert latest_status(reversed(sample)) == {"S1": "delivered", "S2": "picked_up"}
    # empty input
    assert latest_status([]) == {}
    # late-arriving old event must not overwrite a newer one
    late = [Event("e4", "S1", "delivered", "15:00"), Event("e1", "S1", "picked_up", "09:00")]
    assert latest_status(late) == {"S1": "delivered"}
    print(latest_status(sample))
    print("all checks passed")
