"""The Today screen plus X buttons. Shared by the snapshot page and the GitHub build."""
import html, json, urllib.parse
e = html.escape

# Tracks from Carlos's public playlists
SONGS = [("1HL3yEnYq8LEyFQ3QegA5V","Crash into Me","Dave Matthews Band"),("18AXbzPzBS8Y3AkgSxzJPb","In the Air Tonight","Phil Collins"),
("1YQWosTIljIvxAgHWTp7KP","Take Five","The Dave Brubeck Quartet"),("38J63ZZpvzDfyl9xnapzVW","Vente Pá Madrid","Ketama"),
("2FfZg072w8RoxlMOR7M4CT","Ants Marching","Dave Matthews Band"),("5HNCy40Ni5BZJFw1TKzRsC","Comfortably Numb","Pink Floyd"),
("2JOEPbuwVf0nafGnMSVEhH","My Favorite Things","John Coltrane"),("51R2M1JgyFfRS3e6v5wCt3","Clandestino","Manu Chao"),
("2nklcPJ3YhYJfC2ibStXz9","#41","Dave Matthews Band"),("26tWBbtjvgi0tipRL2VQ2X","Brothers in Arms","Dire Straits"),
("3zIuHdD8dkh1vPxQu334T7","Blue Train","John Coltrane"),("4LiU7PS9jl71h9JtMACiwj","Sara","El Último De La Fila"),
("65JmIZCsgkw2mbfobxt1CR","Grey Street","Dave Matthews Band"),("5gOd6zDC8vhlYjqbQdJVWP","Baker Street","Gerry Rafferty"),
("7CrNF9zL7tIQ2269DVxzST","Blue Rondo à la Turk","The Dave Brubeck Quartet"),("5VEbIsn42Z8D3bz3RsjQcV","Lágrimas de oro","Manu Chao"),
("2BjUvisO4UVAtTHs4lYiqu","Satellite","Dave Matthews Band"),("2y42xAsl6dfMeVXQgOYsUw","Wicked Game","Chris Isaak"),
("1CDBaGlisZlOJzvx88lL8A","Song For My Father","Horace Silver"),("3ovjw5HZZv43SxTwApooCM","Wind of Change","Scorpions")]

# region: [(resort, lat, lon, official report)]
RESORTS = {
 "Mammoth":[("Mammoth Mountain",37.6308,-119.0326,"https://www.mammothmountain.com/on-the-mountain/mammoth-snow-report")],
 "Reno":[("Mt. Rose",39.3149,-119.8857,"https://skirose.com/snow-report/")],
 "Utah":[("Alta",40.5884,-111.6386,"https://www.alta.com/weather"),
         ("Snowbird",40.5830,-111.6508,"https://www.snowbird.com/the-mountain/mountain-report/current-conditions-weather/"),
         ("Park City",40.6514,-111.5080,"https://www.skiutah.com/snowreport/")]}

X_TOPICS = {"Football":"Steelers OR \"Arizona Cardinals\" OR \"Sun Devils\"","Golf":"PGA Tour OR golf","Formula 1":"F1",
 "Ski & Trail":"Mammoth OR Alta OR \"Mt Rose\" snow","Style":"\"REI\" OR \"California Cowboy\"","San Diego Table":"San Diego restaurant",
 "Music":"\"Dave Matthews Band\"","Flights & Travel":"airline OR \"San Diego airport\""}

def a(url, text, cls=""):
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener">{text}</a>'

def x_button(section):
    q = X_TOPICS.get(section)
    if not q: return ""
    return a("https://x.com/search?" + urllib.parse.urlencode({"q": q, "f": "live"}), "See what X is saying", "xbtn")

def today(top, games, weather, snow):
    """top: (topic,title,url,source). games: (team,detail,ISO start or '',url). snow: {region: html}."""
    rows = "".join(f'<li><b>{n}</b><div><small>{e(t)}</small>{a(u, e(title))}<span>{e(src)}</span></div></li>'
                   for n,(t,title,u,src) in enumerate(top[:5], 1))
    cards = "".join(f'<div class="game"><h3>{e(team)}</h3><p>{e(detail)}</p><strong data-start="{e(start)}"></strong>{a(url, "Check score", "btn")}</div>'
                    for team,detail,start,url in games)
    buttons = "".join(f'<button type="button" data-r="{i}">{e(r)}</button>' for i,r in enumerate(snow))
    panels = "".join(f'<div class="panel" data-r="{i}" hidden>{body}</div>' for i,body in enumerate(snow.values()))
    return f'''<section id="today"><h2 id="hello">Today</h2>
<article><h3>Top 5</h3><ol class="five">{rows}</ol></article>
<article><h3>Game day</h3>{cards}</article>
<article><h3>San Diego weather</h3><div id="wx">{weather}</div></article>
<article><h3>Snow report</h3><div class="pick">{buttons}</div>{panels}</article>
</section>
<script>
(function(){{
var d=new Date(),h=d.getHours();
document.getElementById('hello').textContent=(h<12?'Good morning':h<16?'Good afternoon':'Good evening')+', Carlos';
function count(){{document.querySelectorAll('[data-start]').forEach(function(el){{
 var t=new Date(el.dataset.start)-Date.now();if(isNaN(t)){{el.textContent='';return}}
 var m=Math.floor(t/6e4);el.textContent=m<=0?'Started or finished':'In '+(m>=1440?Math.floor(m/1440)+'d ':'')+Math.floor(m%1440/60)+'h '+(m%60)+'m'}})}}
count();setInterval(count,30000);
var b=[].slice.call(document.querySelectorAll('.pick button')),p=document.querySelectorAll('.panel');
function pick(i){{b.forEach(function(x,n){{x.classList.toggle('on',n===i);x.setAttribute('aria-pressed',n===i);p[n].hidden=n!==i}})}}
b.forEach(function(x,n){{x.addEventListener('click',function(){{pick(n)}})}});pick(0);
}})();
</script>'''

CSS = """
.five{list-style:none;margin:0;padding:0}.five li{display:flex;gap:12px}.five b{font:700 28px Georgia,serif;color:var(--accent)}
.five small{display:block;text-transform:uppercase;font-size:12px;color:var(--soft)}
.game{padding:12px 0;border-top:1px solid var(--line)}.game h3{color:var(--ink)}.game p{margin:4px 0}.game strong{display:block;font-size:24px;color:var(--accent)}
.btn,.xbtn,.pick button{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;margin-top:8px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 16px system-ui;text-decoration:none}
li a.btn{display:inline-flex}.xbtn{display:flex;margin:0 0 12px;background:#000;color:#fff;border-color:#000}
.pick{display:flex;gap:8px}.pick button{flex:1}.pick button.on{background:var(--accent);border-color:var(--accent);color:var(--card)}
.resort{padding:12px 0;border-top:1px solid var(--line);margin-top:10px}.resort b{font-size:20px}.resort p{margin:4px 0}.big{font-size:30px;font-weight:700}
.bar{display:flex;align-items:center;gap:10px;margin-top:10px;padding:8px 10px;border-radius:14px;background:rgba(0,0,0,.28);color:#fff;text-decoration:none;min-height:44px}
.bar[hidden]{display:none}.bar div{flex:1;min-width:0}.bar small{display:block;font-size:11px;text-transform:uppercase;opacity:.85}
.bar b{display:block;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bar img{width:40px;height:40px;border-radius:8px}.bar i{font-style:normal;font-size:20px}
"""

BRANDS = ["Patagonia","Arc'teryx","The North Face","prAna","Vuori","Smartwool","Cotopaxi","Columbia","Mountain Hardwear","REI Co-op"]
def brands():
    links = "".join(a("https://www.rei.com/search?" + urllib.parse.urlencode({"q": b + " men's"}), e(b), "btn") for b in BRANDS)
    return f'<article><h3>Brands at REI</h3><div class="brands">{links}</div></article>'
CSS += ".brands{display:grid;grid-template-columns:1fr 1fr;gap:0 8px}.brands a.btn{text-align:center;padding:0 8px}\n"

def top_bar():
    """Header strip: song of the day."""
    songs = json.dumps(SONGS).replace("</", "<\\/")
    out = f'''<a class="bar" id="play" target="_blank" rel="noopener" href="https://open.spotify.com/"><div><small>Song of the day</small><b id="song"></b><span id="artist"></span></div><i>&#9654;</i></a>
<script>(function(){{var d=new Date(),S={songs},s=S[Math.floor((d-d.getTimezoneOffset()*6e4)/864e5)%S.length];
document.getElementById('song').textContent=s[1];document.getElementById('artist').textContent=s[2];document.getElementById('play').href='https://open.spotify.com/track/'+s[0]}})();</script>'''
    return out

# song chip sits to the right of the page title
CSS += """
header{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:10px;align-items:center}
header h1{grid-area:1/1;font-size:28px;white-space:nowrap}header>p{grid-column:1/-1}
#play{grid-area:1/2;margin:0;padding:6px 8px;gap:6px}#play small{font-size:9px;white-space:nowrap}#play b{font-size:13px;line-height:1.25}#play i{font-size:14px}
#play span{display:block;font-size:11px;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
"""

# palette: iron grey #484A47, blue slate #5C6D70, icy blue #B2DDF7, dusty rose #A37774, salmon #E88873
CSS += """
:root{--bg:#B2DDF7;--card:#fff;--ink:#484A47;--soft:#5C6D70;--line:#8fbfdc;--accent:#5C6D70;--head:#5C6D70}
html:root[data-theme=dark]{--bg:#484A47;--card:#3a3c39;--ink:#fff;--soft:#d3dadb;--line:#5C6D70;--accent:#E88873;--head:#5C6D70}
h2{border-bottom-color:#E88873}article{border-top:4px solid #A37774}.five b{color:#A37774}
html .top a.on,html .pick button.on{background:#E88873;border-color:#E88873;color:#2f312f}
.xbtn{background:#5C6D70;border-color:#5C6D70;color:#fff}
html[data-theme=dark] .five b{color:#E88873}
"""

# keep the song chip compact on wide screens
CSS += "#play{justify-self:start;width:100%;max-width:340px}\n"
