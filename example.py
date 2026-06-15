import datetime
import random
from storage import DatetimeEventStore

store = DatetimeEventStore()

start_ts = datetime.datetime(2000, 1, 1).timestamp()
end_ts = datetime.datetime(2020, 1, 1).timestamp()

for i in range(10000):
    dt = datetime.datetime.fromtimestamp(
        random.randint(int(start_ts), int(end_ts))
    )
    store.store_event(at=dt, event="Event number %d." % i)

count, events = store.get_events(
    start=datetime.datetime(year=2018, month=1, day=1),
    end=datetime.datetime(year=2018, month=2, day=1)
)

print(f"{count} événements trouvés")
for event in events:
    print(event)