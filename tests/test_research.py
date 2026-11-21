"""Exercise query planning and source-linked, escaped matrix outputs with test data."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import research
from test_evidence import fixture

SCRIPT = Path(research.__file__)


def comparison_fixture():
    data = fixture()
    row = data['records'][0]
    row['observation'] = 'vendor_claim'
    row['payment'].update(kind='listed_price', details='Fixture USD 9 per month')
    data['competitors'] = [
        {'name': 'Fixture A', 'plan': 'Pro',
         'price': {'value': 'USD 9/month', 'evidence_ids': ['TEST-1']},
         'free_boundary': None,
         'features': {'CSV export': {'value': 'Vendor says CSV', 'evidence_ids': ['TEST-1']}}},
        {'name': 'Fixture B', 'plan': 'Unknown', 'price': None, 'free_boundary': None},
    ]
    return data


class QueryTests(unittest.TestCase):
    def test_queries_use_channel_syntax_and_roundtrip_unicode(self):
        rows = research.search_queries('票据整理', '自由职业者', 'zh', '2026-01-01')
        self.assertEqual(len(rows), 25)
        self.assertEqual(len({row['intent'] for row in rows}), 5)
        self.assertEqual(len({row['channel'] for row in rows}), 5)
        for row in rows:
            self.assertEqual(parse_qs(urlsplit(row['url']).query)['q'][0], row['query'])
            self.assertIn('票据整理', row['query'])
            self.assertIn('自由职业者', row['query'])
            if row['channel'] == 'Reddit native':
                self.assertIn(' AND ', row['query'])
                self.assertNotIn('since:', row['query'])
                self.assertNotIn('after:', row['query'])
            elif row['channel'] == 'GitHub issues':
                self.assertIn('is:issue in:title,body', row['query'])
                self.assertIn('updated:>=2026-01-01', row['query'])
            elif row['channel'] == 'X native':
                self.assertIn('since:2026-01-01', row['query'])
            else:
                self.assertIn('after:2026-01-01', row['query'])

    def test_date_and_blank_terms_fail_without_writing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'queries.md'
            for product, since in [('x', '2026-02-30'), ('  "  ', '2026-01-01')]:
                result = subprocess.run([sys.executable, str(SCRIPT), 'queries', '--product', product,
                                         '--audience', 'freelancer', '--since', since, '--output', str(output)],
                                        capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(output.exists())

    def test_generated_queries_are_explicitly_unexecuted_and_markup_is_literal(self):
        rows = research.search_queries('invoice | `<script>', 'freelancer')
        rendered = research.render_queries(rows)
        self.assertIn('no searches have been executed', rendered)
        self.assertIn('&#124;', rendered)
        self.assertIn('&#96;', rendered)
        self.assertEqual(len(rendered.splitlines()[-25:]), 25)


class MatrixTests(unittest.TestCase):
    def test_known_values_carry_sources_and_missing_features_stay_unknown(self):
        data = comparison_fixture()
        self.assertEqual(research.validate_competitors(data, public=True), [])
        headers, rows, sources = research.matrix_rows(data)
        self.assertEqual(headers[-1], 'CSV export')
        self.assertIsNone(rows[1][-1])
        self.assertEqual(len(sources), 1)
        for output in (research.render_markdown(data), research.render_html(data)):
            self.assertIn('USD 9/month', output)
            self.assertIn('TEST-1', output)
            self.assertIn('vendor_claim', output.replace('\\_', '_'))
            self.assertIn('Unknown / 未知', output)
            self.assertLess(output.index('Fixture A'), output.index('Fixture B'))
        self.assertNotIn('not supported', research.render_markdown(data))

    def test_nonoriginal_or_excluded_sources_cannot_back_comparison_facts(self):
        for change in [{'status': 'excluded'}, {'status': 'lead'},
                       {'access': 'prior_record', 'origin': 'historical'},
                       {'access': 'snippet'}, {'observation': 'synthetic'}]:
            with self.subTest(change=change):
                data = comparison_fixture()
                data['records'][0].update(change)
                self.assertTrue(research.validate_competitors(data))
        for refs in [[], ['missing'], ['TEST-1', 'TEST-1'], [[]]]:
            data = comparison_fixture()
            data['competitors'][0]['price']['evidence_ids'] = refs
            self.assertTrue(research.validate_competitors(data))

    def test_unknown_is_allowed_but_uncited_text_and_duplicate_plan_are_rejected(self):
        data = comparison_fixture()
        data['competitors'][0]['price'] = 'USD 9/month'
        self.assertTrue(research.validate_competitors(data))
        data['competitors'][0]['price'] = None
        self.assertEqual(research.validate_competitors(data), [])
        data['competitors'].append(deepcopy(data['competitors'][0]))
        self.assertTrue(research.validate_competitors(data))
        data['competitors'][-1]['plan'] = 'Enterprise'
        self.assertEqual(research.validate_competitors(data), [])

    def test_bad_optional_shapes_report_errors(self):
        for value in [None, {}, [], 'text', [None]]:
            data = comparison_fixture()
            data['competitors'] = value
            self.assertTrue(research.validate_competitors(data))
        for field, value in [('name', []), ('plan', None), ('features', []),
                             ('price', {}), ('free_boundary', {'value': '', 'evidence_ids': ['TEST-1']})]:
            data = comparison_fixture()
            data['competitors'][0][field] = value
            self.assertTrue(research.validate_competitors(data))

    def test_html_and_markdown_escape_untrusted_cells_headers_and_urls(self):
        data = comparison_fixture()
        data['competitors'][0]['name'] = '<script>alert("test")</script> | [bad](javascript:x)'
        cell = data['competitors'][0]['features'].pop('CSV export')
        data['competitors'][0]['features']['<img src=x onerror=alert(1)>'] = cell
        data['records'][0]['source'] = 'https://example.org/a)"<script>?q=()#frag)'
        self.assertEqual(research.validate_competitors(data), [])
        html = research.render_html(data)
        self.assertNotIn('<script>', html)
        self.assertNotIn('<img ', html)
        self.assertIn('&lt;script&gt;', html)
        markdown = research.render_markdown(data)
        self.assertNotIn('[bad](javascript:x)', markdown)
        self.assertNotIn('<script>', markdown)
        self.assertIn('%29', markdown)
        self.assertIn('\\|', markdown)

    def test_public_mode_covers_matrix_text_too(self):
        data = comparison_fixture()
        data['competitors'][0]['price']['value'] = 'See material:private#price'
        self.assertEqual(research.validate_competitors(data), [])
        self.assertTrue(research.validate_competitors(data, public=True))

    def test_cli_exports_both_formats_and_preserves_ledger(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / 'ledger.json'
            md, html = Path(folder) / 'out/matrix.md', Path(folder) / 'out/matrix.html'
            content = json.dumps(comparison_fixture())
            src.write_text(content, encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), 'compare', str(src),
                                     '--markdown', str(md), '--html', str(html), '--public'], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('USD 9/month', md.read_text(encoding='utf-8'))
            self.assertTrue(html.read_text(encoding='utf-8').startswith('<!doctype html>'))
            self.assertEqual(src.read_text(encoding='utf-8'), content)
            self.assertEqual(research.evidence.validate(json.loads(content)), [])

    def test_cli_rejects_alias_paths_and_invalid_data_before_any_export(self):
        with tempfile.TemporaryDirectory() as folder:
            src, md, html = [Path(folder) / name for name in ('ledger.json', 'matrix.md', 'matrix.html')]
            data = comparison_fixture()
            content = json.dumps(data)
            src.write_text(content, encoding='utf-8')
            for outputs in [[], ['--markdown', str(src)], ['--markdown', str(md), '--html', str(md)]]:
                result = subprocess.run([sys.executable, str(SCRIPT), 'compare', str(src), *outputs], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(md.exists())
                self.assertEqual(src.read_text(encoding='utf-8'), content)
            data['competitors'][0]['price']['evidence_ids'] = ['missing']
            src.write_text(json.dumps(data), encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), 'compare', str(src),
                                     '--markdown', str(md), '--html', str(html)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(md.exists())
            self.assertFalse(html.exists())


if __name__ == '__main__':
    unittest.main()
