"""Check that every line and pier code the app asks OVapi for still exists.

GVB can renumber lines or piers at a timetable change. The app would then lose its live times,
so this check fails loudly (GitHub mails the repository owner) and the app needs an update.
Keep these lists in step with IJeyeCore/Sources/IJeyeCore/RouteCatalog.swift.
"""
import json, sys, urllib.request

LINES = [f'GVB_{n}_{d}' for n in (915, 902, 901, 906, 900, 903, 908, 909, 910, 911) for d in (1, 2)]
PIERS = ['30009915', '30009925', '30009911', '30009910', '30009906', '30009905', '30009902', '30009903',
         '30009901', '30009900', '30009913', '30009914', '30009923', '30009922', '30009921', '30009920',
         '30009919', '30009918']
AGENT = 'IJeye code check (+https://minutendurenuren.nl/ijeye)'


def get(path):
    req = urllib.request.Request('http://v0.ovapi.nl/' + path, headers={'User-Agent': AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


lines = get('line/' + ','.join(LINES))
missing = [code for code in LINES if not lines.get(code)]
piers = get('tpc/' + ','.join(PIERS))
missing += [code for code in PIERS if code not in piers]
if missing:
    sys.exit('Codes no longer known to OVapi: ' + ', '.join(missing))
print(f'ok: {len(LINES)} lines, {len(PIERS)} piers')
