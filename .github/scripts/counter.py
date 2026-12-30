"""Draws the counter shown at the top of the profile. Usage: GH_TOKEN=... python counter.py OUTDIR
The numbers are GitHub's contribution graph (commits, pull requests, issues and reviews,
private ones included as GitHub shows them). If GitHub does not answer fully, nothing is
written, so the previous picture stays."""
import datetime as dt, json, os, pathlib, sys, urllib.request

USER = 'Uditpandya07'
BLUE, DEEP, FOAM, MIST, AMBER, MINT = '#0f3a69', '#082748', '#e8f1f4', '#a9c3d8', '#ffcb5c', '#9ff0d0'
MONO = "ui-monospace,'Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"


def ask(query):
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': query}).encode(),
                                 headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                                          'User-Agent': 'profile-counter'})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    if data.get('errors') or not data.get('data', {}).get('user'):
        sys.exit('GitHub did not answer fully, keeping the old picture: ' + str(data.get('errors'))[:300])
    return data['data']['user']


def graph(month):
    """Returns (all-time contributions, contributions in the month given as YYYY-MM)."""
    years = ask(f'{{user(login:"{USER}"){{contributionsCollection{{contributionYears}}}}}}')
    years = years['contributionsCollection']['contributionYears']
    fields = ' '.join(
        f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z")'
        '{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}'
        for y in years)
    calendars = [c['contributionCalendar'] for c in ask(f'{{user(login:"{USER}"){{{fields}}}}}').values()]
    total = sum(c['totalContributions'] for c in calendars)
    days = {d['date']: d['contributionCount'] for c in calendars for w in c['weeks'] for d in w['contributionDays']}
    return total, sum(n for date, n in days.items() if date.startswith(month))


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


def centred(number, centre, top, w, h):
    shown = f'{number:,}'
    width = sum(w * .4 if c == ',' else w for c in shown) + 6 * (len(shown) - 1)
    return digits(number, centre + width / 2, top, w, h)[0]


def picture(total, month_total, month, stamp, mobile):
    W, H = (420, 268) if mobile else (840, 160)
    label = f'{total:,} GitHub contributions overall, {month_total:,} in {month}, checked {stamp}'
    body = [f'<rect width="{W}" height="{H}" rx="18" fill="{BLUE}"/>',
            f'<rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="12" fill="none" stroke="{MIST}" stroke-opacity=".35"/>']
    x = 26 if mobile else 34
    body.append(f'<circle class="pulse" cx="{x + 5}" cy="32" r="5" fill="{MINT}"/>')
    body.append(text(x + 18, 37, 'LIVE CONTRIBUTIONS', 13, MINT, weight=700, extra=' letter-spacing="2"'))
    if mobile:
        body.append(text(W / 2, 68, 'OVERALL', 13, AMBER, 'middle', 700, ' letter-spacing="2"'))
        body.append(centred(total, W / 2, 78, 44, 60))
        body.append(text(W / 2, 166, f'THIS MONTH · {month.upper()}', 13, AMBER, 'middle', 700, ' letter-spacing="2"'))
        body.append(centred(month_total, W / 2, 176, 44, 60))
        body.append(text(W / 2, 254, f'checked {stamp}', 11, MIST, 'middle'))
    else:
        body.append(text(W - x, 37, f'checked {stamp}', 12, MIST, 'end'))
        body.append(text(W / 4 + 8, 62, 'OVERALL', 13, AMBER, 'middle', 700, ' letter-spacing="2"'))
        body.append(centred(total, W / 4 + 8, 74, 46, 64))
        body.append(f'<path d="M{W / 2} 56v84" stroke="{MIST}" stroke-opacity=".35"/>')
        body.append(text(W * .75 - 8, 62, f'THIS MONTH · {month.upper()}', 13, AMBER, 'middle', 700, ' letter-spacing="2"'))
        body.append(centred(month_total, W * .75 - 8, 74, 46, 64))
    css = ('.roll{animation:roll 1.6s cubic-bezier(.2,.8,.2,1) backwards}@keyframes roll{from{transform:translateY(0)}}'
           '.pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}'
           '@media(prefers-reduced-motion:reduce){.roll,.pulse{animation:none}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">'
            f'<title>{label}</title><style>{css}</style>{"".join(body)}</svg>')


def main():
    out = pathlib.Path(sys.argv[1])
    ist = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)
    total, month_total = graph(f'{ist:%Y-%m}')
    stamp = f'{ist.day} {ist:%b, %H:%M} IST'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'commits.svg').write_text(picture(total, month_total, f'{ist:%B}', stamp, False), encoding='utf-8')
    (out / 'commits-m.svg').write_text(picture(total, month_total, f'{ist:%B}', stamp, True), encoding='utf-8')
    print('overall', total, 'this month', month_total, stamp)


main()
