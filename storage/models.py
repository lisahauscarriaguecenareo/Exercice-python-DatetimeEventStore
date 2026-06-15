import datetime
from dataclasses import dataclass


@dataclass
class Event:
    """
    Represent an event associated with a datetime timestamp.

    This dataclass is the public-facing representation of a stored event,
    returned by DatetimeEventStore.get_events(). Using a dataclass instead
    of a plain tuple makes the API more readable and extensible — new fields
    like tags or location can be added without breaking existing code.

    Attributes:
        at (datetime.datetime): The datetime the event is associated with.
        data (str): The event data.
    """

    at : datetime.datetime
    data : str