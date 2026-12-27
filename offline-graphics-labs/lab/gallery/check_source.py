"""Verify the recorded example offline without rebuilding the renderer."""
from pathlib import Path
import hashlib
import json
import route_check

base = Path(__file__).resolve().parent
record = json.loads((base/'evidence.json').read_text())
for entry in record['sources'] + record['images'] + [record['viewer']]:
    path = base/entry['name']
    if entry in record['images']:
        path = base/'frames'/entry['name']
    if not path.exists() and entry not in record['sources']:
        print('Optional local artifact absent', entry['name'])
        continue
    assert path.is_file()
    assert len(path.read_bytes()) == entry['bytes'], entry['name']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], entry['name']
assert record['external_requests'] == record['page_errors'] == 0
assert len(record['checks']) == 2
examples = [route_check.FULL, [e for e in route_check.FULL if e != (3,1)], []]
expected = [list(route_check.census(g)[:3]) for g in examples]
for check in record['checks']:
    assert check['offline'] and not check['http_cache'] and check['service_workers'] == 'blocked'
    assert check['graph_counts'] == expected
    assert check['keyboard_turn_degrees'] == 15
    assert check['blocked_return_stays_in_sculpture']
    assert check['hidden_links_at_start'] == 0
    if 'WebGL' in check['renderer']:
        reset = check['restore']
        assert reset['same_length'] and reset['same_state'] and reset['compared'] > 0
        assert reset['gl_error'] == reset['changed_bytes'] == 0
    route = check['route_ids']
    assert route[:3] == [0, 1, 3] and (3, 1) not in examples[1]
    assert set(zip(route, route[1:])) == set(route_check.FULL)
print('Source digests and recorded checks agree. No rendering or browser was run.')
