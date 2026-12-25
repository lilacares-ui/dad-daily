#!/usr/bin/env python3
"""Build public/index.html from Google News RSS searches. Standard library only."""
import html, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

from art import ART
from today import today, x_button, a, top_bar, CSS, RESORTS

PACIFIC = ZoneInfo("America/Los_Angeles")
PER_CARD = 4

# Edit this list to change what Carlos sees: (section, art, [(card, search words, photo feed)])
# A photo feed is (source name, feed address, words a title must contain). None means search only.
SECTIONS = [
    ("Football", "football", [
        ("Steelers", "Pittsburgh Steelers", ("Steelers Depot", "https://steelersdepot.com/feed/", "")),
        ("Cardinals", "Arizona Cardinals NFL", None),
        ("Arizona State", '"Arizona State" Sun Devils football', None),
        ("Northern Arizona", '"Northern Arizona" Lumberjacks football', None)]),
    ("Golf", "golf", [("Tour news", "PGA Tour OR LIV golf", None),
                      ("Gadgets", "new golf rangefinder OR launch monitor", None)]),
    ("Formula 1", "f1", [("F1", '"Formula 1"', ("Motorsport Week", "https://motorsportweek.com/feed/", "F1"))]),
    ("Ski & Trail", "outdoors", [("Snow", "Mammoth OR Tahoe ski snow", None),
        ("New gear", "new hiking outdoor gear", ("GearJunkie", "https://gearjunkie.com/feed", ""))]),
    ("Style", "style", [
        ("Patagonia", 'Patagonia clothing OR jacket OR "Worn Wear"', None),
        ("The North Face", '"The North Face"', None),
        ("Mountain Hardwear", '"Mountain Hardwear"', None),
        ("Columbia", '"Columbia Sportswear"', None),
        ("REI", '"REI Co-op" OR "REI" outdoor', None),
        ("California Cowboy", '"California Cowboy" shirt', None)]),
    ("San Diego Table", "food", [("Dining", "San Diego fine dining OR Michelin OR new restaurant", None)]),
    ("Music", "music", [("Dave Matthews Band", '"Dave Matthews"', None),
        ("Classic rock", '"Phil Collins" OR "Pink Floyd" OR "AC/DC" OR "Jimmy Buffett"', None),
        ("Jazz & brass", '"Herb Alpert" OR "Arturo Sandoval" OR "Miles Davis" jazz', None),
        ("En español", '"Manu Chao" OR Ketama OR "El Ultimo de la Fila"', None)]),
    ("Flights & Travel", "travel", [
        ("Flights", "airline flights news", ("Live and Let's Fly", "https://liveandletsfly.com/feed/", "")),
        ("San Diego airport", '"San Diego" airport flights', None),
        ("Travel", "travel news", None)]),
]

MEDIA = "{http://search.yahoo.com/mrss/}"
CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"

def photo(node):
    for tag in (MEDIA + "content", MEDIA + "thumbnail", "enclosure"):
        for found in node.iter(tag):
            url = found.get("url", "")
            kind = found.get("type", "") or found.get("medium", "")
            if url.startswith("https://") and (tag == MEDIA + "thumbnail" or "image" in kind
                                              or re.search(r"\.(jpe?g|png|webp)($|\?)", url, re.I)):
                return url
    for field in (CONTENT, "description"):
        match = re.search(r'<img[^>]+src=["\'](https://[^"\']+)', node.findtext(field) or "")
        if match:
            return html.unescape(match.group(1))
    return ""

# filler that is not really news: results archives, betting, TV listings, stock notes
SKIP = re.compile(r"past results|leaderboard|tee times|betting|\bodds\b|promo code|how to watch|live stream|"
                  r"after dark|\bradio\b|sponsored|\bstocks?\b|shares of|nyse|nasdaq|marketbeat", re.I)

def parse(xml_bytes, default_source="", must=""):
    items = []
    for node in ET.fromstring(xml_bytes).iter("item"):
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        source = (node.findtext("source") or "").strip() or default_source
        try:
            when = parsedate_to_datetime(node.findtext("pubDate"))
        except (TypeError, ValueError):
            continue
        if not title or not link.startswith(("https://", "http://")) or must not in title or SKIP.search(f"{title} {source}"):
            continue
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        if source and title.endswith(" - " + source):
            title = title[: -len(source) - 3]
        items.append((when, title, link, source, photo(node)))
    items.sort(reverse=True)
    return items[:PER_CARD]

def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "CarlosDaily/1.0 (personal feed reader)"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()

def fetch(query, feed=None):
    if feed:
        name, address, must = feed
        try:
            items = parse(download(address), name, must)
            if items:
                return items
        except Exception as error:
            print(f"{name}: {error}", file=sys.stderr)
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": query + " when:14d", "hl": "en-US", "gl": "US", "ceid": "US:en"})
    return parse(download(url))


TEAMS = [("Steelers", "football/nfl", "pit"), ("Cardinals", "football/nfl", "ari"),
         ("Arizona State", "football/college-football", "9"), ("Northern Arizona", "football/college-football", "2464")]

def games(get=download):
    out = []
    for name, league, team in TEAMS:
        page = f"https://www.espn.com/{league.split('/')[1]}/team/_/{'id' if team.isdigit() else 'name'}/{team}"
        try:
            upcoming = json.loads(get(f"https://site.api.espn.com/apis/site/v2/sports/{league}/teams/{team}"))["team"].get("nextEvent")
            if not upcoming:
                out.append((name, "No upcoming game listed", "", page))
                continue
            event = upcoming[0]
            start = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
            if (datetime.now(timezone.utc) - start).days > 4:
                continue  # season over
            out.append((name, f"{event['name']}, {start.astimezone(PACIFIC):%a %b %d, %I:%M %p}", event["date"], page))
        except Exception as error:
            print(f"{name} schedule: {error}", file=sys.stderr)
            out.append((name, "Schedule unavailable right now", "", page))
    try:
        race = json.loads(get("https://api.jolpi.ca/ergast/f1/current/next.json"))["MRData"]["RaceTable"]["Races"][0]
        start = f"{race['date']}T{race.get('time', '12:00:00Z')}"
        out.append(("Formula 1", f"{race['raceName']}, {race['date']}", start, "https://www.formula1.com/en/racing"))
    except Exception as error:
        print(f"F1 schedule: {error}", file=sys.stderr)
        if datetime.now(PACIFIC).strftime("%Y-%m-%d") < "2027-03-12":
            out.append(("Formula 1", "Bahrain Grand Prix, March 12-14, 2027", "2027-03-12T08:00:00Z",
                        "https://www.formula1.com/en/racing/2027"))
    return out

def snow_panels():
    return {region: "".join(
        f'<div class="resort" data-lat="{lat}" data-lon="{lon}"><b>{name}</b><p class="live">Loading snowfall...</p>'
        + a(url, "Official snow report", "btn") + "</div>" for name, lat, lon, url in resorts)
        for region, resorts in RESORTS.items()}

# Weather and snowfall load on the phone, so they are current every time he opens the page
LIVE = """<script>
(function(){
function get(lat,lon){return fetch('https://api.open-meteo.com/v1/forecast?latitude='+lat+'&longitude='+lon+'&daily=snowfall_sum,temperature_2m_max,temperature_2m_min&past_days=1&forecast_days=4&temperature_unit=fahrenheit&precipitation_unit=inch&timezone=America%2FLos_Angeles').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){return j.daily})}
function n(v){return Math.round(v*10)/10}
function load(){
get(32.7157,-117.1611).then(function(d){document.getElementById('wx').innerHTML='<p><span class="big">'+Math.round(d.temperature_2m_max[1])+'\u00b0</span> high today, low '+Math.round(d.temperature_2m_min[1])+'\u00b0</p><p>Tomorrow '+Math.round(d.temperature_2m_max[2])+'\u00b0</p>'}).catch(function(){document.getElementById('wx').textContent='Weather unavailable right now.'});
document.querySelectorAll('[data-lat]').forEach(function(el){var p=el.querySelector('.live');get(el.dataset.lat,el.dataset.lon).then(function(d){var s=d.snowfall_sum;p.innerHTML='<span class="big">'+n(s[1])+'"</span> today<br>Yesterday '+n(s[0])+'" \u00b7 next 3 days '+n(s[2]+s[3]+s[4])+'"<br><small>Weather-model estimate</small>'}).catch(function(){p.textContent='Snowfall unavailable. Use the official report.'})})}
load();document.addEventListener('visibilitychange',function(){if(!document.hidden)load()});
})();
</script>"""

def build(get=fetch, schedule=games):
    e = html.escape
    sections, found, leads = [], 0, []
    oldest = datetime.min.replace(tzinfo=timezone.utc)
    for number, (name, art, cards) in enumerate(SECTIONS):
        out = []
        for card, query, feed in cards:
            try:
                items = get(query, feed)
            except Exception as error:
                print(f"{card}: {error}", file=sys.stderr)
                items = []
            found += len(items)
            if items:
                leads.append((items[0][0], name, card, items[0]))
            rows = "".join(
                f'<li><a href="{e(link)}" target="_blank" rel="noopener">'
                + (f'<img src="{e(image)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if image else "")
                + f'{e(title)}</a><span>{e(source)} &middot; {when.astimezone(PACIFIC):%b %d, %I:%M %p}</span></li>'
                for when, title, link, source, image in items) or "<li>Nothing new right now.</li>"
            newest = items[0][0] if items else oldest
            out.append((newest, f"<article><h3>{e(card)}</h3><ul>{rows}</ul></article>"))
        out.sort(key=lambda pair: pair[0], reverse=True)
        cards_html = "".join(block for _, block in out)
        sections.append((out[0][0], number, name,
                         f'<section id="s{number}"><h2>{e(name)}</h2>{x_button(name)}{ART[art]}{cards_html}</section>'))
    if not found:
        sys.exit("No headlines fetched; keeping the previous site.")
    sections.sort(key=lambda s: s[0], reverse=True)
    nav = [f'<a href="#s{number}">{e(name)}</a>' for _, number, name, _ in sections]
    body = [block for *_, block in sections]
    top, seen = [], set()
    for when, section, card, item in sorted(leads, key=lambda lead: lead[0], reverse=True):
        if section not in seen:
            seen.add(section)
            top.append((card, item[1], item[2], f"{item[3]} - {when.astimezone(PACIFIC):%b %d, %I:%M %p}"))
    nav.insert(0, '<a href="#today">Today</a>')
    body.insert(0, today(top, schedule(), "Loading weather...", snow_panels()) + LIVE)
    stamp = datetime.now(PACIFIC).strftime("%A, %B %d at %I:%M %p Pacific")
    with open("template.html", encoding="utf-8") as f:
        page = f.read().replace("</style>", CSS + "</style>", 1)
    page = page.replace("{{TOP}}", top_bar()).replace("{{STAMP}}", stamp).replace("{{NAV}}", "".join(nav)).replace("{{BODY}}", "".join(body))
    os.makedirs("public", exist_ok=True)
    with open("public/index.html", "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Wrote {found} headlines")

if __name__ == "__main__":
    build()
