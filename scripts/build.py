"""Composes the profile pictures: background slice + glass cards + petals.
Standard library only. Run from the repository root: python3 scripts/build.py
Cards found in cards/ (made by the workflow) are placed inside the picture."""
import base64, random, textwrap, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS, CARDS = Path('assets'), Path('cards')
PINK, INK, LAV = '#ffc2d6', '#fff4f7', '#d7c6ff'
BOLD = ' font-weight="bold"'

def uri(data, mime):
    return f'data:{mime};base64,' + base64.b64encode(data).decode()

def text(x, y, s, size=24, fill=INK, anchor='start', bold=False, serif=False, extra=''):
    fam = "Georgia,'Times New Roman',serif" if serif else "'Segoe UI',Helvetica,Arial,sans-serif"
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
            f'{BOLD if bold else ""} {extra}>{escape(s)}</text>')

def lines(x, y, s, width, size=22, gap=32, **kw):
    return ''.join(text(x, y + i * gap, l, size, **kw) for i, l in enumerate(textwrap.wrap(s, width)))

def glass(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="#371630" fill-opacity=".70" '
            f'stroke="{PINK}" stroke-opacity=".28"/>')

def title(s, y=76):
    return text(600, y, s, 50, anchor='middle', bold=True, serif=True,
                extra='stroke="#3a1230" stroke-width="7" paint-order="stroke"')

def petals(w, h, seed):
    r = random.Random(seed)
    out = ''
    for _ in range(max(4, w * h // 26000)):
        dur, size = r.uniform(6, 13) * max(h, 300) / 500, r.uniform(.5, 1.25)
        colour = r.choice(['#ffd9e5', '#f7b7cb', '#fff0f4', '#ee9db9'])
        out += (f'<g transform="translate({r.uniform(0, w):.0f} -30)"><g class="p" style="animation-duration:{dur:.1f}s;animation-delay:-{r.uniform(0, dur):.1f}s">'
                f'<path transform="scale({size:.2f})" d="M10 19C2 14 1 5 6 1l4 3 4-3c5 4 4 13-4 18Z" fill="{colour}" opacity="{r.uniform(.5, .9):.2f}"/></g></g>')
    return out

def picture(name, w, h, content, label, css=''):
    bg = uri((ASSETS / 'bg' / f'{name}.jpg').read_bytes(), 'image/jpeg')
    # Petals are drawn before the content, so they pass behind the cards.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
           f'<style>.p{{animation:fall linear infinite}}@keyframes fall{{0%{{transform:translate(0,0) rotate(0)}}50%{{transform:translate(55px,{h // 2 + 30}px) rotate(180deg)}}'
           f'100%{{transform:translate(20px,{h + 60}px) rotate(360deg)}}}}@media (prefers-reduced-motion:reduce){{.p{{display:none}}}}{css}</style>'
           f'<image href="{bg}" width="{w}" height="{h}"/>{petals(w, h, len(name) * 97 + h)}{content}</svg>')
    (ASSETS / f'{name}.svg').write_text(svg, encoding='utf-8')

def card(file, x, y, w, h):
    path = CARDS / file
    if path.exists():
        return f'<image href="{uri(path.read_bytes(), "image/svg+xml")}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
    return text(x + w / 2, y + h / 2 + 8, 'Appears after the first workflow run', 22, PINK, 'middle')

def icon(slug):
    """Icon from skillicons.dev, cached in assets/icons. None if unreachable."""
    path = ASSETS / 'icons' / f'{slug}.svg'
    if not path.exists():
        try:
            req = urllib.request.Request(f'https://skillicons.dev/icons?i={slug}', headers={'User-Agent': 'profile-build'})
            data = urllib.request.urlopen(req, timeout=20).read()
            if b'<svg' not in data:
                return None
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
        except OSError:
            return None
    return uri(path.read_bytes(), 'image/svg+xml')

# ---------- header ----------
phrases = ['Building Digital Experiences', 'Turning Ideas Into Reality', 'Exploring Full-Stack Development',
           'Designing Modern Interfaces', 'Always Learning. Always Creating.']
c = ('<ellipse cx="600" cy="500" rx="560" ry="200" fill="url(#h)"/><defs><radialGradient id="h"><stop offset="0" stop-color="#2d0e26" stop-opacity=".85"/>'
     '<stop offset=".6" stop-color="#2d0e26" stop-opacity=".55"/><stop offset="1" stop-color="#2d0e26" stop-opacity="0"/></radialGradient></defs>')
c += text(600, 485, 'AMIT HALDER', 92, anchor='middle', bold=True, serif=True, extra='letter-spacing="8"')
c += text(600, 540, 'Software Developer | Frontend Developer | Creative Builder', 28, anchor='middle')
c += ''.join(text(600, 600, p, 36, PINK, 'middle', serif=True, extra=f'class="t" style="animation-delay:{i * 3}s"') for i, p in enumerate(phrases))
picture('header', 1200, 960, c, 'Amit Halder: Software Developer, Frontend Developer, Creative Builder',
        '.t{opacity:0;animation:type 15s linear infinite}@keyframes type{0%{opacity:1;clip-path:inset(0 100% 0 0)}8%{clip-path:inset(0 0 0 0)}19%{opacity:1}20%,100%{opacity:0}}'
        '@media (prefers-reduced-motion:reduce){.t{animation:none}.t:first-of-type{opacity:1}}')

# ---------- link buttons ----------
def button(name, label, left):
    x = 300 if left else 20
    c = f'<rect x="{x}" y="30" width="280" height="70" rx="35" fill="#ffd0df"/>' + text(x + 140, 75, label, 28, '#4a1837', 'middle', True)
    picture(name, 600, 130, c, label)

button('portfolio-a', 'Portfolio', True)
button('github-a', 'GitHub', False)

# ---------- about ----------
c = title('About Me') + glass(60, 108, 1080, 392)
y = 158
for para in ["I'm a Computer Science & Engineering student passionate about software development, modern web technologies, and creating meaningful digital experiences.",
             'I enjoy experimenting with technologies, developing creative solutions, building modern interfaces, and transforming ideas into real-world applications.',
             'Currently exploring frontend development and expanding my knowledge toward full-stack engineering.']:
    c += lines(95, y, para, 52, 21, 30)
    y += 30 * len(textwrap.wrap(para, 52)) + 18
facts = [('Name', 'Amit Halder'), ('Role', 'Aspiring Software Developer'), ('Education', 'B.Tech CSE, First Year'), ('Location', 'India'),
         ('Focus', 'Frontend Development'), ('Interests', 'UI/UX, Software Eng., Full-Stack'), ('Learning', 'Node.js and MERN Stack')]
for i, (k, v) in enumerate(facts):
    c += text(700, 160 + i * 50, k, 18, LAV, bold=True) + text(820, 160 + i * 50, v, 20)
picture('about', 1200, 520, c, "About me: first-year B.Tech Computer Science student in India, focused on frontend development, learning Node.js and the MERN stack.")

# ---------- tech stack ----------
groups = [('Languages', [('C', 'c'), ('Python', 'py'), ('JavaScript', 'js'), ('HTML5', 'html'), ('CSS3', 'css')]),
          ('Frameworks & Tech', [('React', 'react'), ('Vite', 'vite'), ('Tailwind CSS', 'tailwind'), ('Node.js (Learning)', 'nodejs'), ('MERN (Exploring)', 'mongodb')]),
          ('Developer Tools', [('VS Code', 'vscode'), ('Git', 'git'), ('GitHub', 'github'), ('npm', 'npm'), ('GitHub Actions', 'githubactions')])]
c = title('Tech Stack')
for g, (name, tools) in enumerate(groups):
    x = 60 + g * 368
    c += glass(x, 108, 344, 372) + text(x + 26, 155, name, 28, PINK, bold=True, serif=True)
    for i, (label, slug) in enumerate(tools):
        y = 180 + i * 56
        data = icon(slug)
        if data:
            c += f'<image href="{data}" x="{x + 26}" y="{y}" width="44" height="44"/>'
        else:
            c += f'<circle cx="{x + 48}" cy="{y + 22}" r="9" fill="{PINK}"/>'
        c += text(x + 86, y + 30, label, 21)
picture('stack', 1200, 500, c, 'Tech stack: C, Python, JavaScript, HTML5, CSS3, React, Vite, Tailwind CSS, Node.js (learning), MERN (exploring), VS Code, Git, GitHub, npm, GitHub Actions')

# ---------- projects ----------
picture('work-title', 1200, 120, title('Featured Work'), 'Featured Work')
projects = [
    ('cuddlpie', 'Cuddlpie', 'An evidence-led communication pattern analysis platform. My part: frontend and UI.', 'Frontend · UI'),
    ('portfolio', 'Personal Portfolio', 'My portfolio site, a glass-style landing page.', 'HTML · CSS · JS  →'),
    ('shop', 'E-commerce Project', 'A React learning project exploring modern shopping interfaces.', 'React'),
    ('focus', 'Study with Focus Flow', 'Focus sounds, a task list and daily goal progress.', 'HTML · CSS · JS  →'),
    ('birthday', 'Happy Birthday Wish', 'Cut the cake and enjoy the confetti.', 'HTML · CSS · JS  →'),
    ('newyear', 'Happy New Year 2026', 'A New Year greeting with a countdown.', 'HTML · CSS · JS  →'),
    ('diwali', 'Diwali Greetings', 'Generate, share and download a Diwali wish.', 'HTML · CSS · JS  →'),
    ('repos', 'More on GitHub', 'See everything I am building and learning.', 'All repositories  →'),
]
for i, (key, name, desc, tag) in enumerate(projects):
    x = 60 if i % 2 == 0 else 12
    c = glass(x, 12, 528, 206) + text(x + 28, 60, name, 32, PINK, bold=True, serif=True)
    c += lines(x + 28, 100, desc, 44, 21, 30) + text(x + 28, 194, tag, 18, LAV, bold=True)
    picture(key, 600, 230, c, f'{name}: {desc}')

# ---------- GitHub signals ----------
c = title('GitHub Signals') + glass(60, 108, 570, 272) + card('stats.svg', 78, 122, 534, 244) + glass(650, 108, 490, 272) + card('top-langs.svg', 668, 122, 454, 244)
picture('stats', 1200, 400, c, 'GitHub profile statistics and most used languages')
picture('streak', 1200, 280, glass(200, 10, 800, 260) + card('streak.svg', 220, 20, 760, 240), 'GitHub contribution streak')
picture('graph', 1200, 380, glass(60, 10, 1080, 360) + card('activity-graph.svg', 75, 18, 1050, 344), 'GitHub activity graph')
c = glass(60, 10, 1080, 400) + card('summary/0-profile-details.svg', 130, 18, 940, 230)
c += card('summary/1-repos-per-language.svg', 90, 255, 500, 145) + card('summary/2-most-commit-language.svg', 610, 255, 500, 145)
picture('summary', 1200, 420, c, 'GitHub profile summary cards')
c = title('My Contribution Garden 🌸') + glass(60, 108, 1080, 232) + card('snake.svg', 90, 120, 1020, 208)
picture('garden', 1200, 360, c, 'My contribution garden: a snake animation over my GitHub contribution graph')

# ---------- connect and footer ----------
c = title("Let's Connect") + glass(180, 108, 840, 80) + text(600, 158, 'Always building. Always learning. Always evolving.', 30, anchor='middle', serif=True)
picture('connect', 1200, 200, c, "Let's connect. Always building. Always learning. Always evolving.")
button('github-b', 'GitHub', True)
button('portfolio-b', 'Portfolio', False)
c = glass(150, 90, 900, 190)
c += ''.join(text(600, 155 + i * 48, l, 34, anchor='middle', serif=True, extra='font-style="italic"') for i, l in
             enumerate(['“Like Sakura blossoms, keep growing, keep creating,', 'and leave something beautiful behind.”']))
c += text(600, 255, 'Amit Halder · India', 20, PINK, 'middle')
picture('footer', 1200, 430, c, 'Like Sakura blossoms, keep growing, keep creating, and leave something beautiful behind.')
