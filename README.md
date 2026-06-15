# datetime-event-store

A lightweight Python package to store and retrieve events associated with datetime timestamps.
Designed to be used and maintained by other developers.

---

## Installation

```bash
git clone https://github.com/ton-repo/datetime-event-store
cd datetime-event-store
pip install .
```

Or in editable mode for development:

```bash
pip install -e .
```

---

## Quick Start

You have a `DatetimeEventStore` object. You can store events with `store_event(at, event)` and retrieve them with `get_events(start, end)`.
You can find a more complete example in `example.py`.

```python
import datetime
import random
from storage import DatetimeEventStore

store = DatetimeEventStore()

# Store 10 000 events over 20 years
start_ts = datetime.datetime(2000, 1, 1).timestamp()
end_ts = datetime.datetime(2020, 1, 1).timestamp()

for i in range(10000):
    dt = datetime.datetime.fromtimestamp(
        random.randint(int(start_ts), int(end_ts))
    )
    store.store_event(at=dt, event="Event number %d." % i)

# Retrieve events for January 2018
count, events = store.get_events(
    start=datetime.datetime(year=2018, month=1, day=1),
    end=datetime.datetime(year=2018, month=2, day=1)
)

print(f"{count} events found")
for event in events:
    print(event)
```

---

## API Reference

### `DatetimeEventStore`

#### `store_event(at, event)`

Stores an event associated with a datetime.

| Parameter | Type | Description |
|-----------|------|-------------|
| `at` | `datetime.datetime` | The datetime to associate with the event |
| `event` | `str` | The event data |

Raises `TypeError` if `at` is not a `datetime` or `event` is not a `str`.

---

#### `get_events(start, end=None)`

Retrieves all events in the range `[start, end]` (both inclusive).

| Parameter | Type | Description |
|-----------|------|-------------|
| `start` | `datetime.datetime` | Start of the range (inclusive) |
| `end` | `datetime.datetime` | End of the range (inclusive). Defaults to `datetime.now()` |

Returns a tuple `(count, generator)`:
- `count` — number of matching events, available immediately without consuming the generator
- `generator` — yields `Event` objects one by one on iteration

Raises `TypeError` if `start` or `end` are not `datetime`.
Raises `ValueError` if `start >= end`.

---

### `Event`

A dataclass representing a stored event as returned by `get_events`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `at` | `datetime.datetime` | The datetime the event is associated with |
| `data` | `str` | The event data |

---

## Design Decisions

### Storage structure — sorted list + bisect

The core data structure is a **sorted list of tuples `(datetime, data)`**, maintained in chronological order at insertion time using Python's `bisect.insort`.

Several alternatives were considered:

**Unsorted list**

The simplest approach. `store_event` is O(1) but `get_events` requires scanning the entire list — O(n) — to find events in range. With 10 000 events, this means 10 000 comparisons on every query. Rejected for being naive on read performance.

**Partitioned lists by year (e.g. one list per year)**

An intuitive idea that reduces the size of each list and therefore the cost of insertion. However it complicates `get_events` for ranges spanning multiple years, which then requires concatenating several lists. The gain on insertion is marginal with ~500 events per year on average. Rejected for added complexity without significant benefit at this scale.

**Chosen approach — sorted list + bisect**

`store_event` is O(n) due to memory shifting on insertion, but O(log n) to find the insertion point. `get_events` is O(log n) to locate the boundaries using `bisect_left` and `bisect_right`, then O(k) to yield the k matching results. No external dependencies. Clean and idiomatic Python.

---

### Return type of `get_events` — (count, generator)

Returning a plain list would materialise all k `Event` objects in memory immediately. A generator yields them lazily one by one, only constructing each `Event` when the caller iterates, more memory-efficient for large result sets.

However a generator alone has no `len()`. This matters in practice: a caller might want to know how many events match a range before deciding whether to process them at all, for example to display a total, paginate results, or skip processing if the count is above a threshold. Since the sorted structure already knows the boundaries via bisect indices, `count = end_index - start_index` is computed for free without constructing a single `Event` object. Returning `(count, generator)` gives the caller both the total count and lazy iteration at zero extra cost.

---

### Event dataclass vs raw tuples

`get_events` could return raw tuples `(datetime, data)`. However tuples are accessed by position — `event[0]`, `event[1]` — which is fragile: adding a field shifts all indices and silently breaks caller code. A `@dataclass` exposes named attributes — `event.at`, `event.data` — which remain stable regardless of future fields added. As this package is intended for use by other developers, the named interface is the safer and more readable contract.

---

### Inclusive boundaries

Both `start` and `end` are inclusive. An event stored exactly at `start` or `end` is returned. This is implemented using `bisect_left` on `start` and `bisect_right` on `(end, chr(0x10FFFF))` — the maximum Unicode character ensures all events at `end` are included regardless of their data string.

---

## Running Tests

```bash
pip install pytest
pytest tests/
```

---

## Limitations & Future Improvements

- **No persistence** — events are stored in memory and lost when the object is destroyed.
- **String-only event data** — the `event` parameter is typed as `str`. A future version could accept any serialisable object.
- **Extensible Event model** — the `Event` dataclass can be extended with fields like `tags` or `location` without breaking existing code, but `store_event` would need an updated signature to accept them.