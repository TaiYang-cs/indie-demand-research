"""Generate search plans and source-linked competitor matrices; no network requests."""
import argparse
from html import escape
import json
from pathlib import Path
import sys
from urllib.parse import urlencode, urlsplit, urlunsplit, quote

import evidence


def phrase(value):
    value = ' '.join(value.replace('"', ' ').split())
    if not value:
        raise ValueError('Search terms must not be empty')
    return f'"{value}"'


def search_queries(product, audience, language='en', since=None):
    if language not in ('zh', 'en'):
        raise ValueError('language must be zh or en')
    if since is not None and not evidence.valid_date(since):
        raise ValueError('since must be YYYY-MM-DD')
    product, audience = phrase(product), phrase(audience)
    base = f'{product} {audience}'
    terms = {
        'zh': [('任务/困难', '麻烦', '手动'), ('替代/迁移', '替代', '导出'),
               ('支付/退款', '付费', '退款'), ('反例/修复', '够用', '已修复'),
               ('分发入口', '推荐', '插件')],
        'en': [('Task/pain', 'manual', 'frustrating'), ('Alternative/migration', 'alternative', 'export'),
               ('Payment/refund', 'paid', 'refund'), ('Counterevidence/fix', 'enough', 'fixed'),
               ('Distribution', 'recommend', 'extension')],
    }[language]
    rows = []
    for intent, first, second in terms:
        words = f'({first} OR {second})'
        queries = [
            ('Google', f'{base} {words}' + (f' after:{since}' if since else ''),
             'https://www.google.com/search', {}),
            ('Google → Reddit index', f'site:reddit.com {base} {words}' + (f' after:{since}' if since else ''),
             'https://www.google.com/search', {}),
            ('Reddit native', f'{product} AND {audience} AND {words}',
             'https://www.reddit.com/search/', {'sort': 'new'}),
            ('GitHub issues', f'is:issue in:title,body {base} {words}' + (f' updated:>={since}' if since else ''),
             'https://github.com/search', {'type': 'issues'}),
            ('X native', f'{base} {words}' + (f' since:{since}' if since else ''),
             'https://x.com/search', {'f': 'live'}),
        ]
        for channel, query, endpoint, params in queries:
            rows.append({'channel': channel, 'intent': intent, 'query': query,
                         'url': endpoint + '?' + urlencode({'q': query, **params})})
    return rows


def md_text(value):
    text = escape(str(value), quote=False).replace('\\', '\\\\')
    for char in ('|', '`', '*', '_', '[', ']'):
        text = text.replace(char, '\\' + char)
    return text.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '<br>')


def source_url(value):
    """Encode URL delimiters that can escape a Markdown link, preserving its scheme."""
    parts = urlsplit(value)
    return urlunsplit((parts.scheme, quote(parts.netloc, safe=':[]'),
                       quote(parts.path, safe='/%:@!$&\'*,;=+~'),
                       quote(parts.query, safe='=&/%:@!$\'*,;+~?'),
                       quote(parts.fragment, safe='/%:@!$&\'*,;=+~?')))


def render_queries(rows):
    lines = ['# Search plan / 搜索计划', '',
             'Generated queries only; no searches have been executed. 仅生成查询，未执行检索。', '',
             'Quoted product/audience terms may be too narrow: relax terms, translate locally, and add product names after discovery.',
             'Language selects clue words, not author location. Reddit has no absolute date filter here; use its time UI. '
             'Google after = indexed update, GitHub updated = issue activity, X since = post date; verify original dates.',
             'Login/index coverage and search syntax may change. A result, recommendation or payment keyword is not verified evidence.', '',
             '| Channel | Intent | Copyable query | Open |', '| --- | --- | --- | --- |']
    for row in rows:
        # Quotes, punctuation and brackets remain literal in code spans.
        query = row['query'].replace('`', '&#96;').replace('|', '&#124;')
        lines.append(f"| {md_text(row['channel'])} | {md_text(row['intent'])} | `{query}` | [Search]({row['url']}) |")
    return '\n'.join(lines) + '\n'


def validate_competitors(data, public=False):
    errors = evidence.validate(data, public=public)
    if errors:
        return errors
    competitors = data.get('competitors')
    if not isinstance(competitors, list) or not competitors:
        return ['competitors must be a nonempty list; see references/research-tools.md']
    records = {row['id']: row for row in data['records']}
    seen = set()

    def check_cell(cell, path):
        if cell is None:
            return
        if not isinstance(cell, dict) or not evidence.nonempty(cell.get('value')):
            errors.append(f'{path} must be null or an object with nonempty value and evidence_ids')
            return
        refs = cell.get('evidence_ids')
        if not isinstance(refs, list) or not refs or any(not evidence.nonempty(ref) for ref in refs):
            errors.append(f'{path}.evidence_ids must be a nonempty list of record IDs')
            return
        if len(refs) != len(set(refs)):
            errors.append(f'{path}: duplicate evidence IDs')
        for ref in refs:
            row = records.get(ref)
            if row is None or row['status'] != 'included' or row['access'] != 'primary':
                errors.append(f'{path}: {ref} must refer to included primary evidence')

    for index, row in enumerate(competitors):
        path = f'competitors[{index}]'
        if not isinstance(row, dict):
            errors.append(f'{path} must be an object')
            continue
        for key in ('name', 'plan'):
            if not evidence.nonempty(row.get(key)):
                errors.append(f'{path}.{key} must be a nonempty string')
        if all(evidence.nonempty(row.get(key)) for key in ('name', 'plan')):
            identity = (row['name'].strip().casefold(), row['plan'].strip().casefold())
            if identity in seen:
                errors.append(f'{path}: duplicate product/plan; merge the row or distinguish region/version')
            seen.add(identity)
        for key in ('price', 'free_boundary'):
            if key not in row:
                errors.append(f'{path}.{key} is required; use null for unknown')
            else:
                check_cell(row[key], f'{path}.{key}')
        features = row.get('features', {})
        if not isinstance(features, dict):
            errors.append(f'{path}.features must be an object')
            continue
        for name, cell in features.items():
            if not evidence.nonempty(name):
                errors.append(f'{path}: feature names must be nonempty strings')
            check_cell(cell, f'{path}.features[{name}]')
    if public:
        blob = json.dumps(competitors, ensure_ascii=False)
        if any(token in blob for token in ('material:', ':\\\\', '/Users/', '/home/')):
            errors.append('competitors: public export contains a private material/path locator')
    return errors


def matrix_rows(data):
    features = list(dict.fromkeys(name for row in data['competitors'] for name in row.get('features', {})))
    headers = ['Product / 产品', 'Plan / 方案', 'Price / 价格', 'Free boundary / 免费边界', *features]
    rows, refs = [], []
    for row in data['competitors']:
        cells = [row['price'], row['free_boundary'], *[row.get('features', {}).get(name) for name in features]]
        rows.append([row['name'], row['plan'], *cells])
        for cell in cells:
            if cell:
                refs.extend(cell['evidence_ids'])
    records = {row['id']: row for row in data['records']}
    return headers, rows, [records[ref] for ref in dict.fromkeys(refs)]


def cell_text(cell):
    if cell is None:
        return 'Unknown / 未知'
    if isinstance(cell, str):
        return cell
    return cell['value'] + ' [' + ', '.join(cell['evidence_ids']) + ']'


MATRIX_NOTE = ('Input order preserved; prices are not ranked or normalized across currency, region or billing period. '
               'Price text should include these terms. Unknown is not absent or free. '
               'Sources retain vendor/user/observation labels; no web verification or competitive scoring was performed. '
               '按输入顺序展示价格阶梯，不跨币种、地区或周期自动比价；未知不代表没有或免费。')


def source_description(row):
    published = row['published_at'] or row['date_note']
    return (f"{row['observation']}; published: {published}; accessed: {row['accessed_at']}; "
            f"locator: {row['locator']}; {row['summary']}; limitation: {row['limitation']}")


def render_markdown(data):
    headers, rows, records = matrix_rows(data)
    lines = ['# Competitor price / feature matrix', '',
             f"As of: {md_text(data['as_of'])} · {md_text(data['product'])}", '', MATRIX_NOTE, '',
             '| ' + ' | '.join(md_text(header) for header in headers) + ' |',
             '| ' + ' | '.join('---' for _ in headers) + ' |']
    lines.extend('| ' + ' | '.join(md_text(cell_text(cell)) for cell in row) + ' |' for row in rows)
    lines.extend(['', '## Sources / 来源', ''])
    for row in records:
        source = row['source']
        link = (f'[Source]({source_url(source)})' if source.startswith(('http://', 'https://'))
                else md_text(source))
        lines.append(f"- **{md_text(row['id'])}** · {link} · {md_text(source_description(row))}")
    if not records:
        lines.append('No cited facts; all comparison values are unknown.')
    return '\n'.join(lines) + '\n'


def render_html(data):
    headers, rows, records = matrix_rows(data)
    head = ''.join(f'<th scope="col">{escape(header)}</th>' for header in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{escape(cell_text(cell))}</td>' for cell in row) + '</tr>' for row in rows)
    sources = []
    for row in records:
        source = row['source']
        link = (f'<a href="{escape(source_url(source), quote=True)}">Source</a>'
                if source.startswith(('http://', 'https://')) else escape(source))
        sources.append(f"<li><strong>{escape(row['id'])}</strong> · {link} · {escape(source_description(row))}</li>")
    return f'''<!doctype html>
<html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Competitor matrix</title>
<style>body{{font:16px/1.6 system-ui,sans-serif;max-width:1200px;margin:32px auto;padding:0 20px;color:#183044;background:#f8fafc}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border:1px solid #cbd5e1;padding:12px;text-align:left;vertical-align:top;white-space:pre-wrap;min-width:130px}}
th{{background:#e2e8f0}}tbody tr:nth-child(even){{background:#f1f5f9}}li{{margin-bottom:14px;overflow-wrap:anywhere}}a{{color:#075985}}</style>
<h1>竞品价格与功能矩阵</h1><p>As of: {escape(data['as_of'])} · {escape(data['product'])}</p>
<p>{escape(MATRIX_NOTE)}</p><div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
<h2>来源 / Sources</h2><ul>{''.join(sources)}</ul>
<p>Unknown / 未知 ≠ 不支持；官方宣称与用户自述请按来源标签解释。</p></html>
'''


def write_output(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    queries = sub.add_parser('queries', help='Generate queries and links without searching')
    queries.add_argument('--product', required=True)
    queries.add_argument('--audience', required=True)
    queries.add_argument('--language', choices=('zh', 'en'), default='en')
    queries.add_argument('--since', help='YYYY-MM-DD; supported date operators only')
    queries.add_argument('--output', type=Path, help='Markdown file; stdout if omitted')
    compare = sub.add_parser('compare', help='Render optional competitors from an evidence 1.0 ledger')
    compare.add_argument('ledger', type=Path)
    compare.add_argument('--markdown', type=Path)
    compare.add_argument('--html', type=Path)
    compare.add_argument('--public', action='store_true', help='Reject private material/path locators')
    args = parser.parse_args(argv)
    try:
        if args.command == 'queries':
            content = render_queries(search_queries(args.product, args.audience, args.language, args.since))
            if args.output:
                write_output(args.output, content)
            else:
                print(content, end='')
        else:
            paths = [args.ledger.resolve()] + [path.resolve() for path in (args.markdown, args.html) if path]
            if len(set(paths)) != len(paths):
                parser.error('Input and output paths must be distinct')
            if len(paths) == 1:
                parser.error('Choose --markdown and/or --html')
            data = json.loads(args.ledger.read_text(encoding='utf-8-sig'))
            errors = validate_competitors(data, public=args.public)
            if errors:
                for error in errors:
                    print(error, file=sys.stderr)
                return 1
            # Render both before writing; invalid data never creates either output.
            markdown, html = render_markdown(data), render_html(data)
            if args.markdown:
                write_output(args.markdown, markdown)
            if args.html:
                write_output(args.html, html)
        return 0
    except (OSError, ValueError) as exc:
        print(f'Cannot generate research output: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
