import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

p = r'd:\Radio Telescope\grg discovery\results\phase5\casda_p5_b7_arxiv.json'
data = json.load(open(p, encoding='utf-8'))
ns = {'a': 'http://www.w3.org/2005/Atom'}
for row in data:
    if any('429' in str(h) for h in row['hits']):
        jn = row['jname']
        short = jn[1:5] + jn[7:12]
        q = urllib.parse.quote(f'cat:astro-ph* AND (all:"{jn[1:]}" OR all:"{short}")')
        url = f'http://export.arxiv.org/api/query?search_query={q}&max_results=5'
        time.sleep(3.5)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'antigravity-grg-audit/1.0'})
            with urllib.request.urlopen(req, timeout=25) as r:
                root = ET.fromstring(r.read())
            hits = [{'id': e.find('a:id', ns).text, 'title': ' '.join(e.find('a:title', ns).text.split())} for e in root.findall('a:entry', ns)]
            row['hits'] = hits
            print(row['id'], jn, 'RETRY OK:', len(hits), hits)
        except Exception as ex:
            print(row['id'], jn, 'RETRY ERR:', ex)
json.dump(data, open(p, 'w', encoding='utf-8'), indent=2)
print('Saved', p)
