# One missing exit · design before the check

Five camera positions form a cross. The south vestibule is the start. The central hall has doors to the vestibule, reading room, sculpture room and north gallery. Each room is six metres wide. The camera is 1.56 metres high. A signed-out visitor has no map teleport or editor controls. Orientation and a room hotspot are the only inputs to traversal.

Keep the same five original panoramas. Test the eight directed transitions in both directions, then remove only the link from the sculpture room to the hall. Test a third case with all hotspots hidden. Check which rooms can be reached from the start and which reachable rooms still have a route back. The first broken layout should have all rooms reachable but a failed return. The fully linked control must have one path from every room to every other room. Confirm the projected directions pass through the modeled doors. Report a graph property, not a claim about a particular vendor, rendering performance, user preference or conversion.

## Additional exhaustive check

The three planned cases matched. An extra test of every link subset caught an error in the initial expected count. It omitted configurations with no link from the hall to the entrance. Of 16 outbound-complete configurations, eight have no route from the hall to the starting room. Another seven permit a return from the hall but strand visitors in at least one leaf. Only one permits every round trip. We corrected the expectation and kept both the independent formulas and breadth-first enumeration.
