"""Draws the commit counter shown at the top of the profile. Usage: python counter.py OUTDIR
Counts commits GitHub can see in public repositories. If GitHub gives a partial answer,
nothing is written, so the previous picture stays."""
import datetime as dt, json, os, pathlib, sys, time, urllib.parse, urllib.request

USER = 'Uditpandya07'
BLUE, DEEP, FOAM, MIST, AMBER, MINT = '#0f3a69', '#082748', '#e8f1f4', '#a9c3d8', '#ffcb5c', '#9ff0d0'
MONO = "ui-monospace,'Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"


def count(query):
    url = 'https://api.github.com/search/commits?per_page=1&q=' + urllib.parse.quote(query)
    head = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-commit-counter'}
    if os.environ.get('GH_TOKEN'):
        head['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    for attempt in range(4):
        data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60))
        if not data['incomplete_results']:
            return data['total_count']
        time.sleep(10 * (attempt + 1))
    sys.exit('GitHub returned a partial count, keeping the old picture')


def text(x, y, s, size, fill, anchor='start', weight=400, extra=''):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>')


def digits(number, right, top, w, h):
    """An odometer: each wheel rolls to its digit when the page opens."""
    shown = f'{number:,}'
    widths = [w * .4 if c == ',' else w for c in shown]
    x = right - sum(widths) - 6 * (len(shown) - 1)
    out, wheel = [], 0
    for c, cw in zip(shown, widths):
        if c == ',':
            out.append(text(x + cw / 2, top + h * .84, ',', h * .7, MIST, 'middle', 700))
        else:
            d = int(c)
            column = ''.join(text(cw / 2, h * i + h * .72, str(i), h * .66, FOAM, 'middle', 700) for i in range(10))
            out.append(f'<rect x="{x:.1f}" y="{top}" width="{cw}" height="{h}" rx="8" fill="{DEEP}" stroke="{MIST}" stroke-opacity=".5"/>'
                       f'<svg x="{x:.1f}" y="{top}" width="{cw}" height="{h}">'
                       f'<g class="roll" style="transform:translateY({-d * h}px);animation-delay:{wheel * .12:.2f}s">{column}</g></svg>'
                       f'<path d="M{x:.1f} {top + h / 2}h{cw}" stroke="{BLUE}" stroke-width="1.5"/>')
            wheel += 1
        x += cw + 6
    return ''.join(out), right - x + sum(widths) + 6 * (len(shown) - 1)


def picture(total, recent, stamp, mobile):
    W, H = (420, 168) if mobile else (840, 112)
    label = f'{total:,} public commits on GitHub, {recent:,} in the last 30 days, checked {stamp}'
    body = [f'<rect width="{W}" height="{H}" rx="18" fill="{BLUE}"/>',
            f'<rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="12" fill="none" stroke="{MIST}" stroke-opacity=".35"/>']
    x = 26 if mobile else 34
    body.append(f'<circle class="pulse" cx="{x + 5}" cy="34" r="5" fill="{MINT}"/>')
    body.append(text(x + 18, 39, 'LIVE COMMIT COUNTER', 13, MINT, weight=700, extra=' letter-spacing="2"'))
    if mobile:
        wheels, _ = digits(total, 0, 52, 44, 62)
        width = sum(17.6 if c == ',' else 44 for c in f'{total:,}') + 6 * (len(f'{total:,}') - 1)
        body.append(f'<g transform="translate({(W + width) / 2:.1f} 0)">{wheels}</g>')
        body.append(text(W / 2, 134, f'+{recent:,} in the last 30 days', 14, AMBER, 'middle', 700))
        body.append(text(W / 2, 152, f'public commits · checked {stamp}', 11, MIST, 'middle'))
    else:
        wheels, _ = digits(total, W - 30, 22, 50, 68)
        body.append(text(x, 66, f'public commits · +{recent:,} in the last 30 days', 16, AMBER, weight=700))
        body.append(text(x, 88, f'checked {stamp}', 12, MIST))
        body.append(wheels)
    css = ('.roll{animation:roll 1.6s cubic-bezier(.2,.8,.2,1) backwards}@keyframes roll{from{transform:translateY(0)}}'
           '.pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}'
           '@media(prefers-reduced-motion:reduce){.roll,.pulse{animation:none}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">'
            f'<title>{label}</title><style>{css}</style>{"".join(body)}</svg>')


def main():
    out = pathlib.Path(sys.argv[1])
    now = dt.datetime.now(dt.timezone.utc)
    total = count(f'author:{USER}')
    recent = count(f'author:{USER} author-date:>={(now - dt.timedelta(days=30)).date()}')
    ist = now + dt.timedelta(hours=5, minutes=30)
    stamp = f'{ist.day} {ist:%b, %H:%M} IST'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'commits.svg').write_text(picture(total, recent, stamp, False), encoding='utf-8')
    (out / 'commits-m.svg').write_text(picture(total, recent, stamp, True), encoding='utf-8')
    print('total', total, 'last 30 days', recent, stamp)


main()
