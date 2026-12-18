"""Refuse to publish a timetable that looks broken: it must cover F2 and reach at least 30 days ahead.

Usage: python3 -I check_timetable.py <ferry-timetable.json>
"""
import datetime, json, sys

data = json.load(open(sys.argv[1]))
days = data.get('days', {})
today = datetime.date.today().strftime('%Y%m%d')
ahead = (datetime.date.today() + datetime.timedelta(days=30)).strftime('%Y%m%d')
problems = []
if not data.get('patterns'):
    problems.append('no patterns')
if not days or max(days) < ahead:
    problems.append(f'data ends {max(days) if days else "nowhere"}, wanted at least {ahead}')
if not any('F2-aToB' in v for k, v in days.items() if k >= today):
    problems.append('no F2 from today on')
if problems:
    sys.exit('Timetable not published: ' + '; '.join(problems))
print(f'ok: {min(days)} to {max(days)}, {len(data["patterns"])} patterns')
