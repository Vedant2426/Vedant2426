"""Render profile graphics using public GitHub data and the standard library."""
import json
import os
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path


def request(path, body=None):
    req = urllib.request.Request('https://api.github.com/' + path,
        data=json.dumps(body).encode() if body else None,
        headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                 'User-Agent': 'Vedant2426-profile', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)


def svg(name, w, h, content):
    Path('assets/' + name + '.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial,sans-serif" font-size="16" fill="#d8eafb">'
        f'<rect width="{w}" height="{h}" rx="14" fill="#091a31"/>{content}</svg>\n')


def render(repos, weeks):
    langs = Counter()
    for r in repos:
        langs.update(r['languages'])
    total = sum(langs.values())
    if not total or not weeks:
        raise ValueError('Missing activity data')
    a = '<text x="24" y="34" fill="#54e0f9">Public projects</text>'
    b = '<text x="24" y="34" fill="#54e0f9">Top languages by code size</text>'
    for i, (label, n) in enumerate([('Original repositories', len(repos)),
            ('Stars received', sum(r['stargazers_count'] for r in repos)),
            ('Forks received', sum(r['forks_count'] for r in repos)),
            ('Languages detected', len(langs))]):
        y = 72 + 31*i
        a += f'<text x="24" y="{y}">{label}</text><text x="374" y="{y}" text-anchor="end">{n}</text>'
    for i, (lang, n) in enumerate(langs.most_common(4)):
        y = 72 + 31*i
        b += f'<text x="24" y="{y}">{escape(lang)}</text><rect x="155" y="{y-10}" width="145" height="9" rx="4" fill="#173955"/><rect x="155" y="{y-10}" width="{145*n/total:.2f}" height="9" rx="4" fill="#51d9fc"/><text x="380" y="{y}" text-anchor="end">{100*n/total:.1f}%</text>'
    svg('stats',400,195,a)
    svg('languages',400,195,b)
    colors = dict(zip(['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE'],
                      ['#15304a','#16547b','#167fa2','#22b6d5','#74f6ff']))
    cells, path = [], []
    for col, week in enumerate(weeks[-53:]):
        days = week['contributionDays']
        for day in days[::(-1 if col%2 else 1)]:
            x, y = 15+16*col, 15+16*day['weekday']
            color = colors[day['contributionLevel']]
            cells.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>')
            path.append(f'{x+6},{y+6}')
    route = 'M'+' L'.join(path)
    for i in reversed(range(7)):
        cells.append(f'<circle r="{6-i*.36}" fill="#defaff" opacity="{1-i*.12}" cx="0" cy="0"><animateMotion dur="32s" begin="{-32+i*.09}s" repeatCount="indefinite" path="{route}"/></circle>')
    svg('snake',874,138,''.join(cells))


if __name__ == '__main__':
    projects = []
    for page in range(1, 101):
        batch = request(f'users/Vedant2426/repos?type=owner&per_page=100&page={page}')
        for repo in batch:
            if repo['private'] or repo['fork'] or repo['name'].lower() == 'vedant2426':
                continue
            repo['languages'] = request('repos/' + repo['full_name'] + '/languages')
            projects.append(repo)
        if len(batch) < 100:
            break
    result = request('graphql', {'query': """{user(login:"Vedant2426"){
        contributionsCollection {contributionCalendar {weeks {
        contributionDays { weekday contributionLevel } }}}}}"""})
    render(projects, result['data']['user']['contributionsCollection']['contributionCalendar']['weeks'])
    file = Path('README.md')
    old = file.read_text()
    left, right = '<!-- activity:start -->', '<!-- activity:end -->'
    assert old.count(left) == old.count(right) == 1
    file.write_text(old.split(left)[0]+left+'''
<p>
  <img width="49%" src="assets/stats.svg" alt="Public repositories, excluding forks and this profile" />
  <img width="49%" src="assets/languages.svg" alt="Top languages by bytes in those repositories" />
</p>

![Snake traversing my GitHub contribution calendar](assets/snake.svg)
'''+right+old.split(right)[1])
