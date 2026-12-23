import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

STATE = Path(__file__).with_name('seen.json')
WEBHOOK = os.environ.get('DISCORD_WEBHOOK_URL', '').strip()
QUERIES = [
    'Heartopia game update patch notes',
    'Heartopia game event announcement',
    'Heartopia redeem code',
    'Heartopia maintenance server',
]
MAX_PER_RUN = 8

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'HeartopiaDiscordNotifier/1.0'})
    with urllib.request.urlopen(req, timeout=25) as response:
        return response.read()

def fetch_news(query):
    rss = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({
        'q': query, 'hl': 'en-US', 'gl': 'US', 'ceid': 'US:en'
    })
    root = ET.fromstring(get(rss))
    result = []
    for item in root.findall('./channel/item'):
        title = (item.findtext('title') or '').strip()
        link = (item.findtext('link') or '').strip()
        guid = (item.findtext('guid') or link).strip()
        published = (item.findtext('pubDate') or '').strip()
        if title and link and 'heartopia' in title.lower():
            result.append({'id': guid, 'title': title, 'url': link, 'date': published})
    return result

def category(title):
    s = title.lower()
    if re.search(r'code|redeem|gift', s): return '🎁 REDEEM CODE', 0xEAB5CF
    if re.search(r'maintenance|downtime|server down', s): return '🛠️ MAINTENANCE', 0xF59E0B
    if re.search(r'event|festival|season', s): return '🎉 EVENT', 0x22C55E
    if re.search(r'patch|update|version|bug fix', s): return '📦 UPDATE', 0x60A5FA
    return '📢 BERITA', 0xA78BFA

def send(item):
    label, color = category(item['title'])
    payload = {'username': 'Heartopia Updates', 'embeds': [{
        'title': item['title'][:256],
        'url': item['url'],
        'description': 'Berita Heartopia terdeteksi. Klik judul untuk membaca sumber dan memverifikasi detailnya.',
        'color': color,
        'fields': [{'name': 'Kategori', 'value': label, 'inline': True}],
        'footer': {'text': 'Google News RSS • Berita bisa berasal dari pihak ketiga'},
        'timestamp': datetime.now(timezone.utc).isoformat()
    }]}
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(WEBHOOK, data=data, headers={'Content-Type': 'application/json', 'User-Agent': 'HeartopiaDiscordNotifier/1.0'}, method='POST')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                response.read()
            return
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 2:
                try: retry = float(json.loads(exc.read()).get('retry_after', 3))
                except Exception: retry = 3
                time.sleep(min(retry + 1, 30))
                continue
            raise

def main():
    if not WEBHOOK or not WEBHOOK.startswith('https://discord.com/api/webhooks/'):
        raise SystemExit('Set GitHub Actions secret DISCORD_WEBHOOK_URL with a valid Discord webhook URL.')
    old = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else None
    seen = set(old or [])
    articles = {}
    for query in QUERIES:
        try:
            for item in fetch_news(query):
                articles[item['id']] = item
        except Exception as exc:
            print(f'Failed to fetch query {query!r}: {exc}')
    if not articles:
        raise SystemExit('No news found. Keeping previous state; retry on next run.')
    if old is None:
        print(f'First run: recording {len(articles)} current articles without sending old notifications.')
        seen.update(articles)
    else:
        fresh = [item for key, item in articles.items() if key not in seen]
        # RSS order is newest first; send a limited number, oldest first.
        for item in reversed(fresh[:MAX_PER_RUN]):
            send(item)
            seen.add(item['id'])
            print('Sent:', item['title'])
        print(f'New: {len(fresh)}; sent: {min(len(fresh), MAX_PER_RUN)}')
        # Mark overflow as seen to avoid repeated backlog notifications.
        seen.update(articles)
    STATE.write_text(json.dumps(sorted(seen)[-3000:], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
