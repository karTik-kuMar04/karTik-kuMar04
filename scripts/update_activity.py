"""Generate local SVG assets from public GitHub API data (Python standard library)."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
USER = 'karTik-kuMar04'
THEMES = {
    'dark': ('#101b25', '#273e4b', '#ecf3f7', '#9eb4c0', '#86e4ce', ['#20333e','#215a51','#32896f','#54b79a','#86e4ce']),
    'light': ('#edf4f3', '#c1d5d1', '#16333c', '#4b646b', '#146d60', ['#d7e6e2','#b3d8cb','#7ebfa9','#3b987d','#146d60']),
}


def request(url, token=None, data=None):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-readme-generator'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    if data is not None:
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, headers=headers, data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=25) as res:
        return json.load(res)


def render(theme, stats=None, calendar=None, date=None):
    bg, border, ink, muted, accent, shades = THEMES[theme]
    def t(x,y,s,size=16,color=ink,weight=400):
        return f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(str(s))}</text>'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 248" role="img" aria-labelledby="title">', '<title id="title">GitHub activity snapshot</title>', f'<rect x="1" y="1" width="838" height="246" rx="16" fill="{bg}" stroke="{border}"/>', t(26,32,'DEVELOPMENT ACTIVITY / PUBLIC SNAPSHOT',13,accent,700)]
    if stats is None:
        out += [t(26,108,'Activity data will appear after the first workflow run.',24,ink,700),t(26,143,'No sample or fabricated metrics are displayed.',15,muted)]
    else:
        for x, label, value in [(26,'PUBLIC REPOSITORIES',stats['public_repos']),(290,'FOLLOWERS',stats['followers']),(550,'CONTRIBUTIONS / 1 YEAR',calendar['totalContributions'] if calendar else '—')]:
            out += [t(x,60,label,12,muted,700),t(x,94,f'{value:,}' if isinstance(value,int) else value,29,ink,700)]
        if calendar:
            weeks=calendar['weeks'][-53:]
            levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
            for i, week in enumerate(weeks):
                for day in week['contributionDays']:
                    out.append(f'<rect x="{26+i*14.9:.1f}" y="{115+day["weekday"]*13}" width="11" height="11" rx="2" fill="{shades[levels.get(day["contributionLevel"],0)]}"/>')
            out += [t(26,227,'Publicly visible contribution calendar',12,muted)]
        else:
            out += [t(26,147,'Contribution calendar unavailable for this update.',16,muted)]
        out += [f'<text x="814" y="227" text-anchor="end" font-family="Arial, sans-serif" font-size="12" fill="{muted}">UTC · {html.escape(date or "")}</text>']
    out.append('</svg>')
    return '\n'.join(out)+'\n'


def main():
    token = os.getenv('GH_TOKEN')
    # Unauthenticated REST returns only public account fields.
    stats = request(f'https://api.github.com/users/{USER}')
    calendar = None
    if token:
        query = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}'''
        try:
            result = request('https://api.github.com/graphql', token, {'query':query,'variables':{'login':USER}})
            if result.get('errors'):
                raise ValueError('GraphQL returned errors')
            calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
        except (urllib.error.URLError, ValueError, KeyError, TypeError) as exc:
            print(f'Contribution calendar unavailable ({type(exc).__name__}); showing public account metrics only.')
    for theme in THEMES:
        (ROOT/'assets'/f'activity-{theme}.svg').write_text(render(theme,stats,calendar,dt.datetime.now(dt.timezone.utc).date().isoformat()),encoding='utf-8')


if __name__ == '__main__':
    main()
