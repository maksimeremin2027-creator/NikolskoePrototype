"""Merge the reviewer's verdicts back into the register.

Input: the CSV or JSON exported from ReviewSurvey34/Проверка_34.html.
Output:
  ReviewSurvey34/registry/verdicts.json   machine-readable verdict table
  ReviewSurvey34/registry/РАСХОЖДЕНИЯ.md  the list of edits for the next build

Usage:  python3 Tools/Survey34/merge_verdicts.py "Проверка_34_отметки.csv"
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'ReviewSurvey34' / 'registry'


def read_csv(path):
    text = path.read_text(encoding='utf-8-sig')
    rows = list(csv.DictReader(text.splitlines(), delimiter=';'))
    return {r['id']: dict(status=r.get('status', ''), note=r.get('note', '')) for r in rows if r.get('id')}


def read_json(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    return data.get('verdicts', data)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    path = Path(sys.argv[1])
    if not path.is_absolute():
        path = (ROOT / path) if (ROOT / path).exists() else Path.cwd() / path
    verdicts = read_json(path) if path.suffix.lower() == '.json' else read_csv(path)
    objects = json.loads((OUT / 'objects.json').read_text(encoding='utf-8'))['rows']
    by_id = {r['id']: r for r in objects}

    unknown = [k for k in verdicts if k not in by_id]
    merged = []
    for oid, v in verdicts.items():
        row = by_id.get(oid)
        if not row or (v.get('status') in ('', 'не проверено') and not v.get('note')):
            continue
        merged.append(dict(id=oid, type=row['type'], subtype=row.get('subtype', ''),
                           x=row['x'], y=row['y'], street=row.get('street', ''),
                           status=v.get('status', ''), note=v.get('note', ''),
                           pano=row.get('pano'), sat=row.get('sat'),
                           reference=row.get('reference', ''), confidence=row.get('confidence')))
    merged.sort(key=lambda r: (r['status'] != 'расхождение', r['id']))
    (OUT / 'verdicts.json').write_text(json.dumps(
        dict(total=len(merged), rows=merged), ensure_ascii=False, indent=1), encoding='utf-8')

    bad = [r for r in merged if r['status'] in ('расхождение', 'нет объекта')]
    lines = ['# Расхождения по версии 33\n',
             f'Отметок получено: {len(merged)}, из них правок: {len(bad)}.\n']
    if unknown:
        lines.append(f'Не найдено в реестре: {", ".join(unknown[:20])}\n')
    if bad:
        lines += ['| ID | Тип | Координаты | Улица | Что не так | Спутник |', '|---|---|---|---|---|---|']
        for r in bad:
            lines.append(f'| {r["id"]} | {r["type"]} | {r["x"]}, {r["y"]} | {r["street"]} | '
                         f'{r["note"] or r["status"]} | [открыть]({r["sat"]}) |')
    else:
        lines.append('Правок нет.')
    (OUT / 'РАСХОЖДЕНИЯ.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'verdicts {len(merged)}, changes {len(bad)} -> {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
