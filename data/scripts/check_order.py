"""Build the spot-check order doc (db doc order/top250) from top-580.csv.
Usage: python3 check_order.py [N=300] > order.json ; then db_write set order/top250 with that JSON.
Covers the top N (default 300) so pairs can straddle the #250 line.
Run after every change to top-580.csv so Spot check tests against the current order."""
import csv, json, time, os, sys
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rows = []
for r in list(csv.DictReader(open(D + '/top-580.csv')))[:N]:
    uri = r.get('LetterboxdURI') or r.get('Letterboxd URI')
    rows.append({'id': uri.rstrip('/').split('/')[-1], 'n': r['Name'], 'y': r['Year'], 'k': '%.1f' % float(r['Rating'])})
print(json.dumps({'rows': rows, 'at': int(time.time() * 1000)}, ensure_ascii=False, separators=(',', ':')))
