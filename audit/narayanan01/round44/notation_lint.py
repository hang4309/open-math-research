#!/usr/bin/env python3
"""Detect glued scalars/prose, preserving exact reviewed exceptions and frozen bytes."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SCALAR = r'(?<![A-Za-z0-9_\\])(?:r|D|q|n|m|h|k|N|e|j|ell)[0-9]+(?:/[0-9]+)?(?=[,;:.)\s]|$)'
WORD = r'(?<![A-Za-z0-9_\\])(?:(?:[Tt]hus|at ?most|[Aa]t ?least|exactly|has|have|baseline|residual|loss|cap|capacity|load|deficit|weight|degree|length|is|are|at|in|of|by|adds|uses|about|remain|entries|exit|and|or|with|from|through|exceeds|including|on|type|all|channel|identity|bound|complete|below|duration|took|but|borrowing|contains|via|positions|respectively|adding|exits|calculates|closure|closures)[0-9]|root[0-9](?![0-9]))'
TO = r'(?<![A-Za-z0-9_\\])to[0-9]'
GLUED = r'\b(?:originalK|selectorU|haveK|hasK|hasr|forr|exactlyfour|allR25|qeven|restoredonce)\b'
PATTERN = re.compile('|'.join([r'K=W[0-9]', r'(?<![A-Za-z0-9_\\])D[0-9]+(?=[A-Z])', r'(?<![A-Za-z0-9_\\])(?:H|W)[0-9]+/[0-9]+', r'(?<![A-Za-z0-9_\\])K[0-9]+/[0-9]+', SCALAR, WORD, TO, r'\b(?:column|control):[0-9]', GLUED]))

def files():
    return [ROOT/'HANDOFF.md', *sorted((ROOT/'research').rglob('*.md')), *sorted((ROOT/'audit').rglob('README.md'))]

def inventory():
    out=[]
    for path in files():
        for number,line in enumerate(path.read_text().splitlines(),1):
            tokens=[m.group() for m in PATTERN.finditer(line)]
            if tokens:
                out.append({'path':str(path.relative_to(ROOT)), 'line':number, 'text':line,
                            'line_sha256':hashlib.sha256(line.encode()).hexdigest(), 'tokens':tokens})
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--inventory',action='store_true');args=ap.parse_args()
    found=inventory()
    if args.inventory:
        print(json.dumps(found,ensure_ascii=False,indent=2));return
    exceptions=json.loads((HERE/'notation_exceptions.json').read_text())['exceptions']
    allow={(x['path'],x['line_sha256']):x for x in exceptions}
    assert len(allow)==len(exceptions), 'Duplicate exception'
    unmatched=[];used=set()
    for row in found:
        key=(row['path'],row['line_sha256']);entry=allow.get(key)
        if entry is None:
            unmatched.append(row);continue
        assert entry['reason'] and entry['tokens']==row['tokens'], ('Changed exception',row)
        if entry['kind']=='frozen-evidence':
            actual=hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()
            assert actual==entry['file_sha256'], ('Frozen file changed',row['path'])
            assert entry['read_as']!=row['text'], ('Missing frozen erratum',row['path'])
        used.add(key)
    stale=set(allow)-used
    result={'scanned_files':len(files()),'candidate_lines':len(found),'reviewed_exception_lines':len(used),
            'unresolved':unmatched,'stale_exceptions':sorted(stale)}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(1 if unmatched or stale else 0)

if __name__=='__main__':main()
