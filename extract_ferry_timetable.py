"""Pull the GVB ferry departures out of the Dutch GTFS feed (gtfs.ovapi.nl) into a small JSON file for the app.

Usage: python3 -I extract_ferry_timetable.py <gtfs-nl.zip> <output.json>

Output:
  {"feedStart": "20261216", "feedEnd": "20271211",
   "patterns": [[minutes after midnight of the service day, ...], ...],
   "days": {"20261218": {"F2-aToB": 0, "F2-bToA": 1, ...}, ...}}
Minutes can exceed 1440 for departures after midnight that belong to the previous service day.
"""
import csv, io, json, math, sys, zipfile

# Pier A of each line, as in the app's RouteCatalog: a trip that starts nearest pier A runs aToB.
PIER_A = {
    'F1': (52.384995, 4.931354), 'F2': (52.38172, 4.9081964), 'F3': (52.38216, 4.9029775),
    'F4': (52.401207, 4.8909264), 'F6': (52.395775, 4.8963494), 'F7': (52.3922, 4.885929),
    'F9': (52.374332, 4.9496875), 'F20': (52.41846, 4.8273478), 'F21': (52.43146, 4.725373),
    'F22': (52.462914, 4.6327147),
}
PIER_B = {
    'F1': (52.377758, 4.9375086), 'F2': (52.3787, 4.905556), 'F3': (52.380608, 4.899631),
    'F4': (52.38082, 4.899144), 'F6': (52.3922, 4.885929), 'F7': (52.401207, 4.8909264),
    'F9': (52.37547, 4.9557266), 'F20': (52.421295, 4.826239), 'F21': (52.434757, 4.7248526),
    'F22': (52.465847, 4.6323557),
}

src, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)


def reader(name):
    return csv.reader(io.TextIOWrapper(z.open(name), encoding='utf-8-sig'))


def dict_rows(name):
    return csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8-sig'))


feed = next(dict_rows('feed_info.txt'))
routes = {r['route_id']: r['route_short_name'] for r in dict_rows('routes.txt')
          if r['agency_id'] == 'GVB' and r['route_type'] == '4' and r['route_short_name'] in PIER_A}
trips = {}
for t in dict_rows('trips.txt'):
    if t['route_id'] in routes:
        trips[t['trip_id']] = (routes[t['route_id']], t['service_id'])
print(f'{len(routes)} ferry lines, {len(trips)} trips', file=sys.stderr)

# First stop and departure time per trip (streaming the 1 GB stop_times file).
first = {}
rd = reader('stop_times.txt')
head = next(rd)
i_trip, i_seq, i_stop, i_dep = (head.index(k) for k in ('trip_id', 'stop_sequence', 'stop_id', 'departure_time'))
for row in rd:
    tid = row[i_trip]
    if tid not in trips:
        continue
    seq = int(row[i_seq])
    if tid not in first or seq < first[tid][0]:
        first[tid] = (seq, row[i_stop], row[i_dep])

need = {v[1] for v in first.values()}
coords = {s['stop_id']: (float(s['stop_lat']), float(s['stop_lon'])) for s in dict_rows('stops.txt') if s['stop_id'] in need}


def dist(a, b):
    return math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))


# service_id -> {key: [minutes]}
by_service = {}
for tid, (_, stop, dep) in first.items():
    line, service = trips[tid]
    p = coords[stop]
    direction = 'aToB' if dist(p, PIER_A[line]) <= dist(p, PIER_B[line]) else 'bToA'
    h, m, _s = (int(x) for x in dep.split(':'))
    by_service.setdefault(service, {}).setdefault(f'{line}-{direction}', []).append(h * 60 + m)

services = set(by_service)
dates = {}
for row in dict_rows('calendar_dates.txt'):
    if row['service_id'] in services and row['exception_type'] == '1':
        dates.setdefault(row['date'], []).append(row['service_id'])

patterns, index, days = [], {}, {}
for date in sorted(dates):
    merged = {}
    for service in dates[date]:
        for key, minutes in by_service[service].items():
            merged.setdefault(key, set()).update(minutes)
    day = {}
    for key, minutes in sorted(merged.items()):
        pattern = tuple(sorted(minutes))
        if pattern not in index:
            index[pattern] = len(patterns)
            patterns.append(list(pattern))
        day[key] = index[pattern]
    days[date] = day

json.dump({'feedStart': feed['feed_start_date'], 'feedEnd': feed['feed_end_date'],
           'source': 'GTFS NL via gtfs.ovapi.nl (CC0)', 'patterns': patterns, 'days': days},
          open(out, 'w'), separators=(',', ':'))
print(f'{len(days)} days, {len(patterns)} patterns', file=sys.stderr)
