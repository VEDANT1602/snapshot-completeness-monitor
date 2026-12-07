# Membership changes after incomplete reads

The fixture contains 8 expected changes across 9 updates. Admitting complete snapshots produced 8 correct events, 0 false events and 0 misses. Comparing the union of each response produced 10 false events, including 6 losses, and missed 1.

The monitor requires one consistent version and an explicit end to its cursor chain. An empty complete snapshot removes the previous members. An incomplete snapshot leaves them in place. The SQLite connection is reopened between attempts. [Decisions by update](decisions.json) · [Committed changes](event-ledger.json)
