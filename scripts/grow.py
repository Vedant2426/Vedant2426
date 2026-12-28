"""Extend Platane's SVG tail once per consumed square, in route order."""
import re
from pathlib import Path


def grow(svg):
    if 'id="growth"' in svg:
        return svg
    # A colored cell changes to the empty color at the time it is eaten.
    meals = sorted(float(t) for t in re.findall(
        r'@keyframes c\d+\{[^{}]*\{[^{}]+\}([\d.]+)%,100%\{fill:var\(--ce\)', svg))
    if len(meals) != len(re.findall(r'@keyframes c\d+\{', svg)):
        raise ValueError("Unrecognized contribution timing")
    if not meals:
        return svg
    duration = int(re.search(r'\.s\{[^}]*?(\d+)ms', svg)[1])
    tail = max(map(int, re.findall(r'<rect class="s s(\d+)"', svg)))
    # The pinned generator moves one grid space per 100 ms. Reuse the
    # last segment's actual keyframes so corners and pauses stay in sync.
    rules, rects = [], []
    for i, pct in enumerate(meals, 1):
        delay = i * 100
        # Grow out of the old tip while the head enters the square.
        start = max(delay, round(pct * duration / 100) - 100)
        end = start + 95
        rules.append(
            f'@keyframes eat{i}{{0%,{100*start/duration:.5f}%{{opacity:0}}'
            f'{100*end/duration:.5f}%,100%{{opacity:1}}}}'
            f'.g{i}{{animation:s{tail} {duration}ms linear {delay}ms infinite,'
            f'eat{i} {duration}ms linear infinite}}')
        rects.append(f'<rect class="g{i}" x="3" y="3" width="10" height="10" rx="3.3"/>')
    svg = svg.replace('</style>', ''.join(rules) + '</style>', 1)
    return svg.replace('<rect class="s s0"', '<g id="growth" fill="var(--cs)">' +
                       ''.join(reversed(rects)) + '</g><rect class="s s0"', 1)


if __name__ == '__main__':
    file = Path('assets/snake.svg')
    file.write_text(grow(file.read_text()))
