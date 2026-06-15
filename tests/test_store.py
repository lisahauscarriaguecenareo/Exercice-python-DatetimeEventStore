import datetime
import pytest
from storage import DatetimeEventStore

@pytest.fixture
def store():
    return DatetimeEventStore()

# Tests for store_event

def test_store_event_basic(store):
    """
    Test basic storing of an event and retrieve it in the correct range returns it.
    """
    dt = datetime.datetime(2018, 1, 15)
    store.store_event(at=dt, event="Test event")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    assert count == 1
    result = list(events)
    assert result[0].at == dt
    assert result[0].data == "Test event"

def test_store_event_invalid_at(store):
    """Pass a non-datetime as at raises an exception."""
    with pytest.raises(Exception):
        store.store_event(at="pas un datetime", event="Test")

def test_store_event_invalid_event(store):
    """Pass a non-string as event raises an exception."""
    with pytest.raises(Exception):
        store.store_event(at=datetime.datetime(2018, 1, 1), event=123)

# Tests for get_events

def test_get_events_empty_range(store):
    """No events in the queried range returns count 0 and empty generator."""
    store.store_event(at=datetime.datetime(2015, 6, 1), event="Hors période")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    assert count == 0
    assert list(events) == []

def test_get_events_multiple(store):
    """Multiple events in range are all returned, out-of-range ones excluded."""
    store.store_event(at=datetime.datetime(2018, 1, 5), event="Event A")
    store.store_event(at=datetime.datetime(2018, 1, 15), event="Event B")
    store.store_event(at=datetime.datetime(2018, 1, 25), event="Event C")
    store.store_event(at=datetime.datetime(2019, 6, 1), event="Hors période")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    assert count == 3

def test_get_events_on_start_boundary(store):
    """An event exactly on the start boundary is included (inclusive start)."""
    dt = datetime.datetime(2018, 1, 1)
    store.store_event(at=dt, event="Sur la borne start")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    assert count == 1

def test_get_events_on_end_boundary(store):
    """An event exactly on the end boundary is included (inclusive end)."""
    dt = datetime.datetime(2018, 2, 1)
    store.store_event(at=dt, event="Sur la borne end")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    assert count == 1

def test_get_events_unsorted_insertion(store):
    """Events inserted out of order are returned sorted by datetime."""
    store.store_event(at=datetime.datetime(2018, 1, 20), event="Troisième inséré")
    store.store_event(at=datetime.datetime(2018, 1, 5), event="Premier inséré")
    store.store_event(at=datetime.datetime(2018, 1, 10), event="Deuxième inséré")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    result = list(events)
    assert result[0].at == datetime.datetime(2018, 1, 5)
    assert result[1].at == datetime.datetime(2018, 1, 10)
    assert result[2].at == datetime.datetime(2018, 1, 20)

def test_get_events_start_greater_than_end(store):
    """Test that start greater than end raises an exception."""
    with pytest.raises(Exception):
        store.get_events(
            start=datetime.datetime(2018, 2, 1),
            end=datetime.datetime(2018, 1, 1)
        )

def test_get_events_invalid_start(store):
    """Pass a non-datetime as start raises an exception."""
    with pytest.raises(Exception):
        store.get_events(start="pas un datetime", end=datetime.datetime(2018, 2, 1))

def test_get_events_returns_event_objects(store):
    """get_events yields Event dataclass instances, not raw tuples."""
    from storage.models import Event
    store.store_event(at=datetime.datetime(2018, 1, 15), event="Test")
    count, events = store.get_events(
        start=datetime.datetime(2018, 1, 1),
        end=datetime.datetime(2018, 2, 1)
    )
    result = list(events)
    assert isinstance(result[0], Event)