"""Darken faint grey-green text colours (light mode only) so helper text reaches about 4.5:1 contrast.
Only `color:` and `--muted:` declarations in rules that are not dark-mode rules are changed."""
import re, glob, sys
MAP = {
 '759287':'5d7a6f','718087':'5d6b71','718078':'5d6c64','718077':'5d6c64','68877c':'557569','687b70':'5a6d62',
 '697b71':'5f7068','59816a':'4a7259','618e7e':'4d7567','6b7d73':'5a6b62','6b7b72':'5a6a61','5f7369':'536860',
 '668474':'557263','658277':'536f64','688071':'586f61','43816d':'356f5c','75867a':'5f6f64','9b8050':'7d6538',
 '557a42':'48693a','75968a':'5a7a6d',
}
DECL = re.compile(r'((?<![-\w])(?:color|--muted)\s*:\s*)#(' + '|'.join(MAP) + r')\b', re.I)
RULE = re.compile(r'([^{}]*)\{([^{}]*)\}')
def fix_css(text, stats):
    def rule(m):
        sel, body = m.group(1), m.group(2)
        if re.search(r'data-theme=\\?"?dark', sel): return m.group(0)
        def rep(d):
            stats[d.group(2).lower()] = stats.get(d.group(2).lower(), 0) + 1
            return d.group(1) + '#' + MAP[d.group(2).lower()]
        return sel + '{' + DECL.sub(rep, body) + '}'
    return RULE.sub(rule, text)
def fix_inline(text, stats):
    def attr(m):
        def rep(d):
            stats[d.group(2).lower()] = stats.get(d.group(2).lower(), 0) + 1
            return d.group(1) + '#' + MAP[d.group(2).lower()]
        return m.group(1) + DECL.sub(rep, m.group(2)) + m.group(3)
    return re.sub(r'(style=")([^"]*)(")', attr, text)
files = glob.glob('css/*.css') + glob.glob('pages/*.html') + glob.glob('articles/*.html') + ['index.html'] + [f for f in glob.glob('js/*.js') if not f.endswith('-data.js')]
total = {}
for f in files:
    s = open(f, encoding='utf-8').read(); stats = {}
    if f.endswith('.css') or f.endswith('.js'):
        new = fix_css(s, stats)
    else:
        parts = re.split(r'(<style[^>]*>.*?</style>)', s, flags=re.S)
        new = ''.join(fix_css(p, stats) if p.startswith('<style') else fix_inline(p, stats) for p in parts)
    if new != s:
        open(f, 'w', encoding='utf-8').write(new)
        print(f, stats)
        for k, v in stats.items(): total[k] = total.get(k, 0) + v
print('TOTAL', total)
