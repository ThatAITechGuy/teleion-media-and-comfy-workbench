"""Check every destination in three versions of one original five-room tour.

Run from a writable directory with Python 3.10+. Only routes.csv is rewritten.
No external websites, images, libraries or data needed.
"""
from collections import deque
import csv
from pathlib import Path

ROOMS = ["Entrance", "Hall", "Reading", "Sculpture", "Gallery"]
OUT = [(1, x) for x in (0, 2, 3, 4)]
FULL = OUT + [(b, a) for a, b in OUT]


def path(arrows, start, end):
    work = deque([(start, [start])])
    seen = {start}
    while work:
        item, route = work.popleft()
        if item == end:
            return route
        for source, target in arrows:
            if item == source and target not in seen:
                seen.add(target)
                work.append((target, route + [target]))
    return []


def census(arrows):
    pairs = {(a, b) for a in range(5) for b in range(5) if path(arrows, a, b)}
    both = {b for a, b in pairs if a == 0 and (b, 0) in pairs}
    return (len(arrows), sum(a == 0 for a, b in pairs), len(both),
            sum(a != b for a, b in pairs))


def explain(route):
    return " > ".join(ROOMS[index] for index in route) or "unreachable"


def main():
    variants = {"all": FULL, "broken": [x for x in FULL if x != (3, 1)], "hidden": []}
    expected = {"all": (8, 5, 5, 20), "broken": (7, 5, 4, 16), "hidden": (0, 1, 1, 0)}
    table = []
    for mode, arrows in variants.items():
        assert census(arrows) == expected[mode]
        print(mode, census(arrows))
        for i, room in enumerate(ROOMS):
            outward, back = path(arrows, 0, i), path(arrows, i, 0)
            table.append([mode, room, explain(outward), explain(back),
                          bool(outward), bool(outward and back)])
    assert path(variants["broken"], 0, 3) == [0, 1, 3]
    assert not path(variants["broken"], 3, 0)
    # A second calculation checks every possible choice of visible link.
    detectable_only_by_return = []
    for n in range(1 << len(FULL)):
        edges = [e for i, e in enumerate(FULL) if n & (1 << i)]
        result = census(edges)
        # All paths between a leaf and a different leaf must pass through the hub.
        reaches_hall = (0, 1) in edges
        reached = 1 + int(reaches_hall) * (1 + sum((1, x) in edges for x in (2, 3, 4)))
        returns = 1 + int(reaches_hall and (1, 0) in edges) * (
            1 + sum((1, x) in edges and (x, 1) in edges for x in (2, 3, 4)))
        assert (reached, returns) == result[1:3]
        if reached == 5 and returns != 5:
            detectable_only_by_return.append(n)
    # Four outbound edges are mandatory to reach all rooms. Of 16 reverse subsets,
    # only the set containing all four reverse edges permits every return.
    assert len(detectable_only_by_return) == 2**4 - 1
    print("Reviewed 256 configurations. Fifteen reach all five rooms but fail a round trip.")
    with Path(__file__).with_name("routes.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["mode", "room", "outbound", "return", "reachable", "round_trip"])
        out.writerows(table)


if __name__ == "__main__":
    main()
