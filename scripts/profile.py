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


def render(repos):
    langs = Counter()
    for r in repos:
        langs.update(r['languages'])
    total = sum(langs.values())
    if not total:
        raise ValueError('Missing activity data')
    a = '<text x="24" y="34" fill="#54e0f9">Public projects</text>'
    b = '<text x="24" y="34" fill="#54e0f9">Top languages by code size</text>'
    colors = ['#51e5fa', '#a39aff', '#67e2c1', '#ffb573']
    for i, (label, n) in enumerate([('Repositories', len(repos)), ('Languages', len(langs))]):
        x = 100 + i*200
        a += f'<text x="{x}" y="115" text-anchor="middle" font-size="58" font-weight="700" fill="{colors[i]}">{n}</text><text x="{x}" y="150" text-anchor="middle">{label}</text>'
    for i, (lang, n) in enumerate(langs.most_common(4)):
        y = 72 + 31*i
        b += f'<text x="24" y="{y}">{escape(lang)}</text><rect x="155" y="{y-10}" width="145" height="9" rx="4" fill="#173955"/><rect x="155" y="{y-10}" width="{145*n/total:.2f}" height="9" rx="4" fill="{colors[i]}"/><text x="380" y="{y}" text-anchor="end">{100*n/total:.1f}%</text>'
    svg('stats',400,195,a)
    svg('languages',400,195,b)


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
    render(projects)
