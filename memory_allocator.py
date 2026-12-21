
PROCESS = [120, 180, 250, 90, 500]
PARTITIONS = [100, 300, 200, 400, 600]
TOTAL_MEMORY = 1600

def choose(blocks, size, method):
    suitable = [i for i, b in enumerate(blocks) if b >= size]
    if not suitable:
        return None
    if method == "First Fit":
        return suitable[0]
    if method == "Best Fit":
        return min(suitable, key=lambda i: blocks[i])
    return max(suitable, key=lambda i: blocks[i])

def fixed_partition(method):
    blocks = PARTITIONS[:]
    used = [False] * len(blocks)
    internal = 0

    print("\nFIXED PARTITION -", method)

    for p, size in enumerate(PROCESS, 1):
        candidates = [
            blocks[i] if not used[i] else 0
            for i in range(len(blocks))
        ]
        idx = choose(candidates, size, method)

        if idx is None:
            print(f"P{p}: Not allocated")
        else:
            used[idx] = True
            waste = blocks[idx] - size
            internal += waste
            print(f"P{p} -> {blocks[idx]} KB, waste={waste} KB")

    free = sum(blocks[i] for i in range(len(blocks)) if not used[i])
    print("Internal fragmentation:", internal, "KB")
    print("Unallocated memory:", free, "KB")

def variable_partition(method):
    memory = [(0, TOTAL_MEMORY, None)]
    print("\nVARIABLE PARTITION -", method)

    for p, size in enumerate(PROCESS, 1):
        holes = [
            i for i, (_, s, owner) in enumerate(memory)
            if owner is None and s >= size
        ]

        if not holes:
            print(f"P{p}: Not allocated")
            continue

        if method == "First Fit":
            idx = holes[0]
        elif method == "Best Fit":
            idx = min(holes, key=lambda i: memory[i][1])
        else:
            idx = max(holes, key=lambda i: memory[i][1])

        start, hole_size, _ = memory[idx]
        memory[idx] = (start, size, f"P{p}")

        if hole_size > size:
            memory.insert(
                idx + 1,
                (start + size, hole_size - size, None)
            )

        print(f"P{p} allocated at address {start}")

    for pid in ["P2", "P4"]:
        for i, (start, size, owner) in enumerate(memory):
            if owner == pid:
                memory[i] = (start, size, None)

    merged = []

    for region in memory:
        if merged and merged[-1][2] is None and region[2] is None:
            s, old, _ = merged[-1]
            merged[-1] = (s, old + region[1], None)
        else:
            merged.append(region)

    memory = merged

    print("\nMemory layout:")
    for start, size, owner in memory:
        print(start, "-", start + size - 1,
              "|", size, "KB |", owner or "FREE")

    holes = [s for _, s, owner in memory if owner is None]
    total_free = sum(holes)
    largest = max(holes, default=0)

    print("Total free memory:", total_free, "KB")
    print("Largest hole:", largest, "KB")
    print("External fragmentation:", total_free - largest, "KB")
    print("Internal fragmentation: 0 KB")

for algorithm in ["First Fit", "Best Fit", "Worst Fit"]:
    fixed_partition(algorithm)
    variable_partition(algorithm)
