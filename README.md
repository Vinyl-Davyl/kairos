# kairos

Small, dependency-free examples for working with **event streams**: data that arrives
late, twice, or out of order, where you still need the correct current state.

## `latest_status.py`

Given a list of events, return the **latest status for each entity**.

Each event has an event ID, an entity ID (for example a shipment, order or device), a
status, and a time. The list may contain **duplicates** and may be **out of time order**.

```python
from latest_status import Event, latest_status

events = [
    Event("e1", "S1", "picked_up",  "09:00"),
    Event("e2", "S1", "in_transit", "11:00"),
    Event("e2", "S1", "in_transit", "11:00"),  # duplicate
    Event("e3", "S2", "picked_up",  "10:00"),
    Event("e4", "S1", "delivered",  "15:00"),
]

latest_status(events)
# {'S1': 'delivered', 'S2': 'picked_up'}
```

### How it works

One pass over the events, keeping only the newest event seen so far for each entity.

- **Out of order:** it compares event timestamps, never list position, so input order does not matter.
- **Duplicates:** a duplicate has the same time as the original, so it can never replace it. No separate de-duplication step is needed.
- **Late events:** an old event that arrives after a newer one does not overwrite it.
- **Ties** (different events, same entity, same time): the one that appears later in the list wins. For real systems, break ties with a status ranking or a per-device sequence number.

### Complexity

|        |                                                                                                  |
| ------ | ------------------------------------------------------------------------------------------------ |
| Time   | O(n), a single pass                                                                              |
| Memory | O(s), where s is the number of distinct entities (one event kept per entity, not the whole list) |

It accepts any iterable, so it also works on a stream or generator without loading all events into memory.

### Run it

Requires Python 3.9+ and nothing else.

```bash
python3 latest_status.py
```

This runs the built-in checks (the example above, reversed input, empty input, and a late-arriving old event) and prints `all checks passed`.

### Where this pattern is useful

Order and parcel tracking, IoT device state, payment status, and any system fed by
unreliable producers such as mobile apps that go offline and sync later, or message
queues that deliver at least once.
