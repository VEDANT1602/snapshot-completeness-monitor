# Data and evaluation boundary

The experiment uses fictional member keys and local pagination responses. Snapshot identity and sequence are trusted provider assertions, not inferred from wall-clock order. There are no live API calls, real audience records, polling service, multi-host replication or provider reliability claims. Initial population is seeded without emitting acquisition events.

The runner reads the committed [snapshots.json](../data/snapshots.json). The [run manifest](../results/manifest.json) records the input and output hashes.
