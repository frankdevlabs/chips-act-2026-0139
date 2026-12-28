#!/usr/bin/env python3
"""ep_amendments.py — turn an EP committee amendments PDF into guide-format markdown.

EP committee texts (AM = tabled amendments, PA/AD = draft/adopted opinion, PR = draft
report) are a numbered list of discrete amendments, each a two-column table
"Text proposed by the Commission | Amendment", optionally followed by a Justification.
This driver reads the PDF's word boxes (`pdftotext -bbox`, poppler — no pip needed),
splits the two columns at the table gutter, and emits one block per amendment in the
shape `extracts/parliament/_TRANSCRIPTION_GUIDE.md` asks for:

    ### Amendment N — <last target line>
    <a id="amendment-N"></a>
    - **Author:** …            (AM documents only)
    - **Target:** …
    - **Action:** Amended | Deleted | New
    **Text proposed by the Commission** / **Amendment** / **Justification**

It transcribes; it does not interpret. Bold/italic emphasis in the PDF is not
reproduced (the two columns diff against each other). Always spot-check the output
against rendered pages (`render_pdf.py`) — see SKILL.md.

Usage:
    ep_amendments.py PDF                  # markdown body to stdout
    ep_amendments.py PDF --sections       # + "## …" headings per part of the proposal
    ep_amendments.py PDF --stats          # JSON stats (count, range, gaps, tablers, actions) to stdout
    ep_amendments.py PDF --json           # parsed amendments as JSON (for verification scripts)
Exit: 0 ok · 2 no amendments parsed / numbering gap (with --strict) · 3 usage.
"""
import argparse, glob, html, json, os, re, subprocess, sys
from collections import Counter

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', re.S)
LINE_TOL = 5.0        # words within this yMin distance belong to one line (pitch is ~13.8)
PARA_GAP = 17.0       # a larger line-to-line distance starts a new paragraph
SUP_H = 10.5         # word boxes lower than this are superscripts / footnote digits
FOOT_Y = 755.0        # page footer band (doc ref / page number / PE number)
HEAD_Y = 40.0
DOCTYPE = re.compile(r'^(Proposal for a |Draft legislative resolution|Motion for a resolution|Draft opinion|Draft report)')
END_OF_AMENDMENTS = re.compile(r'^(ANNEX\b|PROCEDURE\b|FINAL VOTE BY ROLL CALL|INFORMATION ON ADOPTION|EXPLANATORY STATEMENT)')
# back matter that follows an adopted opinion (AD); it can start while the last amendment's table is still open
BACK_MATTER = re.compile(r'^(ANNEX: (DECLARATION|ENTITIES)|PROCEDURE – |FINAL VOTE BY ROLL CALL|INFORMATION ON ADOPTION)')
LIST_START = re.compile(r'^[‘\'"“]?(\(\d+[a-z]{0,2}\)|\([a-z]{1,4}\)|\d+[a-z]?\.|[a-z]{1,2}\)|\d+[a-z]?\)|[-–—•]\s)')
HEADERS = ('Text proposed by the Commission', 'Present text', 'Draft legislative resolution',
           'Motion for a resolution', 'Text proposed by the Council', 'Draft opinion')

ARTICLE_NAMES = {}   # filled from extracts/commission/ (see load_article_names): {1: 'Article 1 — Subject matter', …}


def load_article_names():
    """Article headings of the Commission proposal, read from this repo's own extracts/commission/ files."""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'extracts', 'commission')
    for f in glob.glob(os.path.join(base, 'COM-*.md')):
        for m in re.finditer(r'^#{2,4} (?:<a [^>]*><\/a>)?\s*Article (\d+)\s*[—–-]\s*(.+?)\s*(?:<a .*)?$', open(f, encoding='utf-8').read(), re.M):
            ARTICLE_NAMES.setdefault(int(m.group(1)), f'Article {m.group(1)} — {m.group(2)}')


def read_lines(pdf, first=None, last=None):
    """Return [(page, y, [(x0, x1, text), …])] for the body of every page, top to bottom."""
    cmd = ['pdftotext', '-bbox']
    if first: cmd += ['-f', str(first)]
    if last: cmd += ['-l', str(last)]
    out = subprocess.run(cmd + [pdf, '-'], capture_output=True, text=True, check=True).stdout
    lines = []; page = (first or 1) - 1
    for chunk in out.split('<page ')[1:]:
        page += 1
        words = [(float(y), float(x0), float(x1), html.unescape(t), float(y1) - float(y))
                 for x0, y, x1, y1, t in WORD.findall(chunk) if HEAD_Y <= float(y) < FOOT_Y]
        words.sort()
        cur = None
        for y, x0, x1, t, h in words:
            if cur is None or y - cur[1] > LINE_TOL:
                cur = [page, y, []]; lines.append(cur)
            cur[2].append((x0, x1, t, h))
        for l in lines:
            if l[0] == page: l[2].sort()
    return lines


def geometry(lines):
    """Left margin and right-column start, taken from the table header rows."""
    lefts = Counter(); rights = Counter()
    for _p, _y, ws in lines:
        lefts[round(ws[0][0])] += 1
    # In a two-column document the right column can out-number the left one: take the leftmost of the frequent starts.
    top = lefts.most_common(1)[0][1]
    left = min(x for x, n in lefts.items() if n >= top * 0.5)
    for _p, _y, ws in lines:                       # right column = most common x of a mid-page line start
        for i, w in enumerate(ws):
            if w[0] > left + 150 and (i == 0 or w[0] - ws[i - 1][1] > 12):
                rights[round(w[0])] += 1; break
    cand = [(n, x) for x, n in rights.items() if left + 200 < x < left + 290]
    right = max(cand)[1] if cand else left + 244
    return float(left), float(right)


SUPERS = str.maketrans('0123456789abcde', '⁰¹²³⁴⁵⁶⁷⁸⁹ᵃᵇᶜᵈᵉ')


def text_of(ws):
    """Join a line's words. A footnote marker (a small-height number on a normal-height line) is written
    as Unicode superscript and glued to the word it follows: "2016/679 5 and" -> "2016/679⁵ and"."""
    normal = any(w[3] >= SUP_H for w in ws)
    out = ''
    for i, w in enumerate(ws):
        sup = normal and w[3] < SUP_H and re.fullmatch(r'\d{1,3}[a-e]?', w[2])
        if sup: out += w[2].translate(SUPERS) if out else w[2].translate(SUPERS)
        else: out += (' ' if out else '') + w[2]
    return out


class Col:
    """Accumulates the lines of one table column (or a full-width zone) into paragraphs."""
    def __init__(self): self.paras = []; self.last = None   # last = (page, y)

    def add(self, page, y, text):
        text = text.strip()
        if not text: return
        new = True
        if self.last is not None and self.paras:
            lp, ly = self.last; prev = self.paras[-1]
            if set(text) <= {'_'} or set(prev) <= {'_'}: new = True
            elif lp == page: new = (y - ly) > PARA_GAP
            else:                                  # page break: no gap to read — decide on the text
                ends = prev.rstrip()[-1:] in '.;:' or prev.rstrip().endswith(('.’', ';’', '.\'', '."', '.”'))
                new = (ends and not text[:1].islower()) or bool(LIST_START.match(text) and prev.rstrip()[-1:] in '.;:,')
        if new or not self.paras: self.paras.append(text)
        else:
            prev = self.paras[-1]
            if prev.endswith('-') and not prev.endswith(' -') and text[:1].isalpha(): self.paras[-1] = prev + text
            else: self.paras[-1] = prev + ' ' + text
        self.last = (page, y)


def tidy(p):
    p = re.sub(r'\s+', ' ', p).strip()
    p = re.sub(r' ([,;.:])(?= |$)', r'\1', p)       # "Europe 4 , the" -> keep marker, drop space before comma
    return p


def parse(pdf, first=None, last=None):
    lines = read_lines(pdf, first, last)
    L, R = geometry(lines)
    split = R - 4.0
    ams = []; cur = None; state = None
    for page, y, ws in lines:
        txt = text_of(ws); x0 = ws[0][0]
        m = re.fullmatch(r'Amendment (\d+)', txt)
        if m and len(ws) == 2 and x0 < L + 80:     # normally at the left margin; a part's first one can sit indented
            cur = {'n': int(m.group(1)), 'page': page, 'authors': [], 'doctype': None, 'target': [],
                   'left_label': None, 'lang': None, 'ref': [], 'L': Col(), 'R': Col(), 'J': Col(), 'hdr_seen': False}
            ams.append(cur); state = 'authors'; continue
        if cur is None: continue
        if BACK_MATTER.match(txt) and txt.upper() == txt:
            cur = None; continue
        if state != 'table' and END_OF_AMENDMENTS.match(txt) and txt.upper() == txt:
            cur = None; continue
        if state == 'authors':
            if DOCTYPE.match(txt): cur['doctype'] = txt; state = 'target'
            else: cur['authors'].append(txt)
            continue
        if state == 'target':
            if abs(x0 - L) < 3 and not any(txt.startswith(h) for h in HEADERS):
                cur['target'].append(txt); continue
            state = 'table'
        if state == 'table':
            mo = re.fullmatch(r'Or\. ([a-z]{2})', txt)
            if mo and x0 > R + 100: cur['lang'] = mo.group(1); state = 'after'; continue
            if txt == 'Justification' and L + 100 < x0 < R + 60: state = 'just'; continue
            lw = [w for w in ws if w[0] < split]; rw = [w for w in ws if w[0] >= split]
            lt, rt = text_of(lw), text_of(rw)
            if not cur['hdr_seen'] and (lt in HEADERS or (rt == 'Amendment' and lt)) :
                cur['left_label'] = lt; cur['hdr_seen'] = True; continue
            if not cur['hdr_seen'] and not lw and x0 > R + 20 and not cur['R'].paras and re.match(r'Proposal for rejection', rt):
                cur['left_label'] = None; cur['hdr_seen'] = True; cur['reject'] = True; continue
            cur['L'].add(page, y, lt); cur['R'].add(page, y, rt); continue
        if state == 'after':                       # between "Or. xx" and the Justification: optional "(32023R2854)"-style reference
            if txt == 'Justification' and x0 > L + 100: state = 'just'
            else: cur['ref'].append(txt)
            continue
        if state == 'just':
            cur['J'].add(page, y, txt)
    out = []
    for a in ams:
        left = [tidy(p) for p in a['L'].paras]; right = [tidy(p) for p in a['R'].paras]
        target = [tidy(t) for t in a['target']]
        tgt = ' — '.join(target)
        if len(right) == 1 and right[0].lower() == 'deleted': action = 'Deleted'
        elif a.get('reject'): action = 'Rejection of the proposal'
        elif '(new)' in tgt: action = 'New'
        else: action = 'Amended'
        authors = ''
        for s in a['authors']:
            s = tidy(s)
            if not authors: authors = s
            elif s.lower().startswith('on behalf'): authors += ', ' + s
            else: authors += ' ' + s
        out.append({'n': a['n'], 'page': a['page'], 'authors': authors, 'doctype': a['doctype'], 'target': target,
                    'action': action, 'left_label': a['left_label'] or 'Text proposed by the Commission',
                    'left': left, 'right': right, 'justification': [tidy(p) for p in a['J'].paras], 'lang': a['lang'], 'ref': tidy(' '.join(a['ref']))})
    return out


def section_key(a):
    t = a['target'][0] if a['target'] else '–'
    if t.strip() in ('–', '-', '—'): return ('whole', 'Proposal as a whole')
    m = re.match(r'(Citation|Recital|Title|Annex)\b', t)
    if m: return (m.group(1), {'Citation': 'Citations', 'Recital': 'Recitals', 'Title': 'Title', 'Annex': 'Annexes'}[m.group(1)])
    m = re.match(r'Article (\d+)(?: ?([a-z]{1,2})(?=\s*(?:\(new\)|–|$)))?', t)
    if m:
        n = int(m.group(1))
        if m.group(2): return (f'art{n}{m.group(2)}', f'Article {n}{m.group(2)} (new)')   # a new article of the proposal
        return (f'art{n}', ARTICLE_NAMES.get(n, f'Article {n}'))
    return ('other', 'Other')


def md_escape(p):
    # keep paragraphs literal: a leading list/heading marker must not turn into markdown structure
    if re.match(r'^(#{1,6} |[-+*] |\d+[.)] )', p): p = '\\' + p if p[0] in '#-+*' else re.sub(r'^(\d+)([.)])', r'\1\\\2', p)
    return p.replace('*', '\\*').replace('<', '&lt;')


def render(ams, sections=False, authors=True):
    out = []; runs = []
    if sections:
        for a in ams:
            k = section_key(a)
            if runs and runs[-1][0] == k: runs[-1][1].append(a['n'])
            else: runs.append([k, [a['n']]])
    starts = {r[1][0]: r for r in runs}
    for a in ams:
        if a['n'] in starts:
            (_k, name), ns = starts[a['n']]
            rng = f'Amendment {ns[0]}' if len(ns) == 1 else f'Amendments {ns[0]}–{ns[-1]}'
            out += [f'## {name} — {rng}', '']
        title = a['target'][-1] if a['target'] else '–'
        if title.strip() in ('–', '-'): title = 'Proposal as a whole'
        out += [f'### Amendment {a["n"]} — {title}', f'<a id="amendment-{a["n"]}"></a>', '']
        if authors and a['authors']: out.append(f'- **Author:** {a["authors"]}')
        out.append(f'- **Target:** {" — ".join(a["target"]) or "–"}')
        out.append(f'- **Action:** {a["action"]}')
        if a['lang'] and a['lang'] != 'en': out.append(f'- **Original language:** {a["lang"]}')
        if a['ref']: out.append(f'- **Reference (as printed):** {a["ref"]}')
        out.append('')
        if a['action'] != 'Rejection of the proposal':
            out += [f'**{a["left_label"]}**', '']
            if a['left']:
                for p in a['left']: out += [md_escape(p), '']
            else: out += ['*(none — new provision)*' if a['action'] == 'New' else '*(no text in this column in the source)*', '']
        out += ['**Amendment**', '']
        if a['action'] == 'Deleted': out += ['*deleted*', '']
        else:
            for p in a['right']: out += [md_escape(p), '']
        if a['justification']:
            out += ['**Justification**', '']
            for p in a['justification']: out += [md_escape(p), '']
    return '\n'.join(out).rstrip() + '\n'


def stats(ams):
    ns = [a['n'] for a in ams]
    gaps = [n for n in range(ns[0], ns[-1] + 1) if n not in set(ns)] if ns else []
    dups = [n for n, c in Counter(ns).items() if c > 1]
    tablers = Counter()
    for a in ams:
        names = re.split(r',\s*on behalf of.*$', a['authors'])[0]
        for nm in [x.strip() for x in names.split(',') if x.strip()]: tablers[nm] += 1
    return {'count': len(ams), 'first': ns[0] if ns else None, 'last': ns[-1] if ns else None, 'gaps': gaps, 'duplicates': dups,
            'actions': dict(Counter(a['action'] for a in ams)), 'languages': dict(Counter(a['lang'] or '-' for a in ams)),
            'with_justification': sum(1 for a in ams if a['justification']),
            'on_behalf': dict(Counter(m.group(1) for a in ams for m in [re.search(r'on behalf of (.*)$', a['authors'])] if m)),
            'empty_right': [a['n'] for a in ams if not a['right']], 'no_target': [a['n'] for a in ams if not a['target']],
            'left_labels': dict(Counter(a['left_label'] for a in ams)),
            'sections': [[section_key(a)[1], a['n']] for i, a in enumerate(ams) if i == 0 or section_key(a) != section_key(ams[i - 1])],
            'tablers': tablers.most_common()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('pdf'); ap.add_argument('--first', type=int); ap.add_argument('--last', type=int)
    ap.add_argument('--sections', action='store_true'); ap.add_argument('--stats', action='store_true')
    ap.add_argument('--json', action='store_true'); ap.add_argument('--strict', action='store_true')
    ap.add_argument('--out')
    try: a = ap.parse_args()
    except SystemExit: sys.exit(3)
    load_article_names()
    ams = parse(a.pdf, a.first, a.last)
    if not ams: print('no amendments parsed', file=sys.stderr); sys.exit(2)
    st = stats(ams)
    if a.stats: res = json.dumps(st, ensure_ascii=False, indent=1) + '\n'
    elif a.json: res = json.dumps(ams, ensure_ascii=False) + '\n'
    else: res = render(ams, a.sections)
    if a.out: open(a.out, 'w').write(res)
    else: sys.stdout.write(res)
    if a.strict and (st['gaps'] or st['duplicates'] or st['empty_right'] or st['no_target']):
        print(f'strict: gaps={st["gaps"]} dups={st["duplicates"]} empty_right={st["empty_right"]} no_target={st["no_target"]}', file=sys.stderr); sys.exit(2)


if __name__ == '__main__':
    main()
