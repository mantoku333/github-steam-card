"""Generate a self-contained Steam profile SVG with Python 3.10+."""
from base64 import b64encode
from pathlib import Path
from random import Random
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
import re
import sys


def download(url):
    req = Request(url, headers={"User-Agent": "github-steam-card/1.0", "Accept-Language": "en"})
    with urlopen(req, timeout=20) as response:
        data = response.read(3_000_001)
        if len(data) > 3_000_000:
            raise ValueError("Steam resource too large")
        return data


def parse(html):
    def field(pattern):
        found = re.search(pattern, html)
        if not found:
            raise ValueError("Missing profile data: check public showcases")
        return found[1]

    def showcase(name, suffix=""):
        return field(r'class="value">\s*([0-9,]+' + suffix +
                     r')\s*</div>\s*<div class="label">' + name + r'</div>')

    stats = (field(r'friendPlayerLevelNum">([0-9]+)<'),
             field(r'Games</span>&nbsp;\s*<span class="profile_count_link_total">\s*([0-9,]+)'),
             showcase("Achievements"), showcase("Avg[.] Game Completion Rate", "%"))
    block = field(r'(?s)class="playerAvatarAutoSizeInner">(.*?)</picture>\s*</div>\s*</div>')
    frame = re.search(r'(?s)class="profile_avatar_frame">.*?<img src="([^"]+)"', block)
    avatar = re.search(r'<(?:img|source)[^>]*?src(?:set)?="(https://avatars[^"]+_full[.]jpg[^"]*)"', block)
    if not avatar:
        raise ValueError("Missing Steam avatar")
    return stats, avatar[1], frame[1] if frame else None


def asset(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not (parts.hostname or "").endswith(".steamstatic.com"):
        raise ValueError("Expected Steam CDN")
    data = download(url)
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "jpeg"
    else:
        raise ValueError("Expected a PNG or JPEG")
    return "data:image/" + mime + ";base64," + b64encode(data).decode("ascii")


def load(uid):
    if not re.fullmatch("[0-9]{17}", uid):
        raise ValueError("Use your 17-digit SteamID64")
    html = download("https://steamcommunity.com/profiles/" + uid + "/?l=english").decode()
    stats, avatar, frame = parse(html)
    return render(stats, asset(avatar), asset(frame) if frame else None)


def render(stats, avatar, frame):
    rng = Random(333)
    records = []
    for _ in range(106):
        x, y = rng.randrange(1180), rng.randrange(344)
        if x < 452 or x > 1050 or y < 35 or y > 304:
            records.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.6,1,1.3])}" fill="#7796c0" opacity=".55"/>')
    for points in [[(19,92),(48,38),(107,55),(138,33)],[(982,28),(1047,51),(1081,102),(1143,90)],[(975,310),(1020,329),(1105,288),(1150,226)]]:
        chain = " ".join(f"{x},{y}" for x,y in points)
        records.append(f'<polyline points="{chain}" fill="none" stroke="#627cb0"/>')
        for k,(x,y) in enumerate(points):
            records.append(f'<path fill="#94eaff" transform="translate({x} {y}) scale({1 if k==1 else .52})" d="M0 -8L2 -2 8 0 2 2 0 8 -2 2 -8 0 -2 -2Z"/>')
    records.append('<text x="497" y="79" font-size="29" font-weight="bold" fill="url(#tone)">Steam</text><path d="M609 72H1004" stroke="#8194be"/>')
    for i, (name, value) in enumerate(zip(("Level", "Games", "Achievements", "Avg. Completion"), stats)):
        if not re.fullmatch(r"[0-9,]+%?", value):
            raise ValueError("Unexpected metric")
        y = 132 + 44*i
        left = 513 + (len(name)+2)*13.4
        right = 990 - len(value)*13.4
        records.append(f"""<g font-size="22">
        <text x="496" y="{y}" fill="#ff92b2">.</text>
        <text x="513" y="{y}" font-weight="bold" fill="#74e9ed">{name}:</text>
        <path stroke="#6198d4" stroke-width="2.3" stroke-dasharray="0.1 8" stroke-linecap="round" d="M{left:.1f} {y-2}H{right:.1f}"/>
        <text text-anchor="end" x="1005" y="{y}" fill="#e1ecff">{value}</text></g>""")
    border = (f'<image x="133" y="38" width="268" height="268" href="{frame}"/>' if frame else
              '<rect x="153" y="58" width="228" height="228" rx="5" fill="none" stroke="#eee" stroke-width="4"/>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="344" viewBox="0 0 1180 344" role="img">
<title>Steam · Level {stats[0]} · {stats[1]} games · {stats[2]} achievements · {stats[3]} average game completion</title>
<defs>
<style>text{{font-family:Consolas,'Liberation Mono',monospace}}@media(prefers-reduced-motion:reduce){{#scan{{display:none}}}}</style>
<linearGradient id="tone"><stop stop-color="#71f3ed"/><stop offset="1" stop-color="#ae97ff"/></linearGradient>
<filter id="mono" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/></filter>
<linearGradient id="band"><stop stop-color="white" stop-opacity="0"/><stop offset=".27" stop-color="white"/><stop offset=".94" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
<mask id="sweep" maskUnits="userSpaceOnUse" x="0" y="0" width="1180" height="344"><g transform="skewX(-27)"><g transform="translate(-950 0)"><animateTransform attributeName="transform" type="translate" values="-950 0;1480 0;1480 0" keyTimes="0;0.78;1" dur="5.8s" repeatCount="indefinite"/><rect width="940" height="344" fill="url(#band)"/></g></g></mask>
<g id="art"><rect width="1180" height="344" fill="#111"/>{''.join(records)}</g></defs>
<use href="#art" filter="url(#mono)"/><g id="scan" mask="url(#sweep)"><use href="#art"/></g>
<image x="150" y="55" width="234" height="234" href="{avatar}"/>{border}</svg>"""
    ET.fromstring(svg)
    return svg


if __name__ == "__main__":
    Path("steam.svg").write_text(load(sys.argv[1]), encoding="utf8")
