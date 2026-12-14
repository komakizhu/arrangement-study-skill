"""只读列出 Obsidian 标题或按行号取出章节及脚注。"""
import argparse
import re
from pathlib import Path

def extract(text, selected):
    lines = text.splitlines()
    heads, notes = {}, {}
    front = bool(lines and lines[0] == '---')
    fence = ''
    for i, line in enumerate(lines):
        if front:
            if i and line in ('---', '...'):
                front = False
            continue
        if fence:
            if re.fullmatch(r' {0,3}' + fence + fence[0] + r'*\s*', line):
                fence = ''
            continue
        m = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if m:
            fence = m[1]
            continue
        m = re.match(r' {0,3}(#{1,6})\s+(.+)', line)
        if m:
            heads[i+1] = (len(m[1]), line)
        m = re.match(r' {0,3}\[\^([^\]]+)\]:', line)
        if m:
            end = i+1
            while end < len(lines) and (not lines[end].strip() or lines[end].startswith(('    ', '\t'))):
                end += 1
            notes[m[1]] = '\n'.join(lines[i:end]).rstrip()
    if not selected:
        return '\n'.join(f'{i} {v[1]}' for i,v in heads.items())
    if set(selected)-heads.keys():
        raise ValueError('请先列目录，使用标题所在的行号')
    keep = set()
    for n in selected:
        stop = next((i for i in heads if i>n and heads[i][0]<=heads[n][0]),len(lines)+1)
        keep.update(range(n-1,stop-1))
    body = '\n'.join(lines[i] for i in sorted(keep)).strip()
    refs = dict.fromkeys(re.findall(r'\[\^([^\]\n]+)\]',body))
    return '\n\n'.join([body]+[notes[k] for k in refs if k in notes and notes[k] not in body])

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('note',type=Path)
    parser.add_argument('headings',type=int,nargs='*')
    args = parser.parse_args()
    try:
        print(extract(args.note.read_text(encoding='utf-8-sig'),args.headings))
    except (ValueError,OSError) as err:
        parser.error(str(err))
