#!/usr/bin/env python3
"""Release privacy scan: run before every package or release.

Looks through every text file in the package for things that shouldn't ship: personal folder paths, e-mail
addresses, API keys and tokens, and any extra words you list in a private terms file (names, projects, model
files). Keep that terms file OUTSIDE the package so the words themselves never ship.

    python tools/privacy_scan.py [package folder] [--terms path/to/private-terms.txt]

The terms file can also be given with the PRIVACY_TERMS environment variable. One word or phrase per line;
lines starting with # are ignored. Exit code 0 means clean, 1 means something was found.
"""
import os, re, sys

TEXT = {'.html', '.htm', '.js', '.json', '.md', '.txt', '.ps1', '.bat', '.cmd', '.command', '.py', '.yml', '.yaml', '.css', '.sh', '.svg'}
PLACEHOLDER = {'you', 'yourname', 'your-name', 'username', 'user', '%username%', '<you>', 'public', 'default', 'all users', 'name', 'me', 'someone', '$env:username', '…', '...'}
RULES = [
    ('Windows user folder', re.compile(r'[A-Za-z]:[\\/]+Users[\\/]+([^\\/"\'`<>\s]+)', re.I)),
    ('Mac user folder', re.compile(r'/Users/([^/"\'`<>\s]+)')),
    ('Linux home folder', re.compile(r'/home/([^/"\'`<>\s]+)')),
    ('E-mail address', re.compile(r'\b[\w.+-]+@[\w-]+\.[\w.-]+\b')),
    ('OpenAI-style key', re.compile(r'\bsk-[A-Za-z0-9_-]{20,}')),
    ('Hugging Face token', re.compile(r'\bhf_[A-Za-z0-9]{30,}')),
    ('Comfy API key', re.compile(r'\bcomfyui-[A-Za-z0-9]{20,}')),
    ('GitHub token', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{30,}')),
    ('AWS key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('Long secret near "key" or "token"', re.compile(r'(?i)(?:key|token|secret)["\'`]?\s*[:=]\s*["\'`]([A-Za-z0-9_\-]{32,})["\'`]')),
]
# public addresses that are meant to be there
ALLOW_EMAIL = re.compile(r'(@routes\.|@example\.(com|org)|noreply|@users\.noreply\.github\.com|^git@github\.com|@sha256|@latest|@\d)', re.I)
ALLOW_HOME = {'claude'}  # placeholder used in docs for a generic Linux account


def terms_from(path):
    if not path or not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8') as f:
        return [t.strip() for t in f if t.strip() and not t.startswith('#')]


def scan(root, terms):
    found = []
    term_rx = [(t, re.compile(re.escape(t), re.I)) for t in terms]
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ('.git', 'node_modules', '__pycache__')]
        for n in fn:
            p = os.path.join(dp, n)
            if os.path.splitext(n)[1].lower() not in TEXT or os.path.abspath(p) == os.path.abspath(__file__):
                continue
            try:
                lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
            except Exception:
                continue
            rel = os.path.relpath(p, root)
            for i, line in enumerate(lines, 1):
                for label, rx in RULES:
                    for m in rx.finditer(line):
                        v = m.group(1) if m.groups() else m.group(0)
                        if label.endswith('folder') and (v.lower().strip('.') in PLACEHOLDER or v.lower() in ALLOW_HOME or v.startswith(('$', '%', '{', '<'))):
                            continue
                        if label == 'E-mail address' and ALLOW_EMAIL.search(m.group(0)):
                            continue
                        found.append((rel, i, label, m.group(0)[:80]))
                for t, rx in term_rx:
                    if rx.search(line):
                        found.append((rel, i, 'Private term', t))
    return found


def main():
    args = sys.argv[1:]
    terms_path = os.environ.get('PRIVACY_TERMS', '')
    if '--terms' in args:
        k = args.index('--terms'); terms_path = args[k + 1]; del args[k:k + 2]
    root = args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    terms = terms_from(terms_path)
    found = scan(root, terms)
    print(f'Scanned {root} with {len(terms)} private term(s).')
    for rel, i, label, what in found:
        print(f'  {rel}:{i}  {label}: {what}')
    print('Clean.' if not found else f'{len(found)} thing(s) to check before releasing.')
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main()
