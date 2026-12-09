"""Refresh contribution artwork from GitHub's contribution calendar."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
USER = 'karTik-kuMar04'
THEMES = {
    'light': ('#20202a', '#636271', '#6950a1', ['#ebe9ef', '#d9cfee', '#bba8df', '#9279c5', '#6950a1']),
    'dark': ('#f0eef5', '#aca8b8', '#bba7e7', ['#302c37', '#514363', '#756094', '#997ec0', '#bba7e7']),
}


def render(theme, calendar=None, date=None):
    ink, muted, accent, shades = THEMES[theme]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 154" role="img" aria-labelledby="title">',
           '<title id="title">GitHub contribution activity</title>',
           f'<text x="0" y="20" fill="{muted}" font-family="Arial, sans-serif" font-size="12" letter-spacing="2">CONTRIBUTION ACTIVITY</text>']
    if calendar is None:
        out += [f'<text x="0" y="75" fill="{ink}" font-family="Georgia, serif" font-size="27">Explore the contribution history ↗</text>',
                f'<path d="M0 105h840" stroke="{accent}" opacity=".35"/>']
    else:
        levels = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
        for i, week in enumerate(calendar['weeks'][-53:]):
            for day in week['contributionDays']:
                level = levels[day['contributionLevel']]
                out.append(f'<rect x="{i * 15.8:.1f}" y="{37 + day["weekday"] * 13}" width="11" height="10" rx="2" fill="{shades[level]}"/>')
        out.append(f'<text x="0" y="148" fill="{muted}" font-family="Arial, sans-serif" font-size="11">Last year · updated {html.escape(date or "")}</text>')
    return '\n'.join(out + ['</svg>', ''])


def main():
    token = os.environ.get('GH_TOKEN')
    if not token:
        sys.exit('GH_TOKEN is required; existing artwork was left unchanged.')
    query = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}'''
    request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': query, 'variables': {'login': USER}}).encode(), headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json', 'User-Agent': 'profile-activity'})
    with urllib.request.urlopen(request, timeout=25) as response:
        result = json.load(response)
    if result.get('errors'):
        sys.exit('GitHub returned GraphQL errors; existing artwork was left unchanged.')
    calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
    date = dt.datetime.now(dt.timezone.utc).date().isoformat()
    # Render both before writing either, so malformed data does not partially update them.
    rendered = {theme: render(theme, calendar, date) for theme in THEMES}
    for theme, svg in rendered.items():
        (ROOT / 'assets' / f'activity-{theme}.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    main()
