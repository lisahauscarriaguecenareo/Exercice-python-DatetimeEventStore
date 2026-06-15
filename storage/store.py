import datetime
from bisect import insort, bisect_right, bisect_left

from storage.models import Event


class DatetimeEventStore:
    """
    Store and retrieve events associated with datetime timestamps.

    Events are stored internally as sorted tuples (datetime, data)
    to allow efficient range queries in O(log n) using binary search.
    """

    def __init__(self):
        self._events = []

    def store_event(self, at, event):
        """
        Store an event at a given datetime.

        Args:
            at (datetime.datetime): The datetime to associate with the event.
            event (str): The event data to store.

        Raises:
            TypeError: If at is not a datetime or event is not a str.
        """
        if at is None or not isinstance(at, datetime.datetime):
            raise Exception('Invalid datetime format, at should be datetime')
        if event is None or not isinstance(event, str):
            raise Exception('Invalid event format, event should be str')

        insort(self._events, (at, event))
        return "Event stored successfully"


    def get_events(self, start, end=None):
        """
        Retrieve all events in a datetime range [start, end] (inclusive).

        Args:
            start (datetime.datetime): Start of the range (inclusive).
            end (datetime.datetime): End of the range (inclusive).
                                     Defaults to now if not provided.

        Returns:
            tuple: (count, generator) where count is the number of matching
                   events and generator yields Event objects one by one.

        Raises:
            TypeError: If start or end are not datetime.
            ValueError: If start >= end.
        """
        if start is None or not isinstance(start, datetime.datetime):
            raise Exception('Invalid datetime format, start should be datetime')
        if end is not None and not isinstance(end, datetime.datetime):
            raise Exception('Invalid datetime format, end should be datetime')
        if end is None:
            end = datetime.datetime.now()
        if start >= end:
            raise Exception('Start date cannot be greater than end date')

        start_index = bisect_left(self._events, (start,))
        end_index = bisect_right(self._events, (end,chr(0x10FFFF)))
        count = end_index - start_index

        def _generator():
            for dt, data in self._events[start_index:end_index]:
                yield Event(at=dt, data=data)

        return count, _generator()