"""Check evidence boundaries, safe export, and failure behavior with synthetic fixtures."""
from copy import deepcopy
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'evidence.py'
spec = importlib.util.spec_from_file_location('evidence', SCRIPT)
evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evidence)


def fixture():
    row = dict.fromkeys(evidence.OPTIONAL_TEXT)
    row.update(id='TEST-1', source='https://example.org/review/1', locator='test fixture',
               channel='fixture', accessed_at='2026-11-15', access='primary', origin='fresh',
               group_id='thread-1', observation='user_report', status='included',
               reason='test only', summary='synthetic test fixture, never publish as research',
               limitation='not real research', date_note='year unavailable', subject_id='author-1',
               payment={'kind': 'self_reported_purchase', 'target': 'alternative',
                        'details': 'test report of a purchase', 'verification': None})
    return dict(schema_version='1.0', run_id='test', as_of='2026-11-15', product='fixture',
                audience='fixture', mode='live', scope='unit tests only',
                searches=[dict(channel='fixture', query='test', searched_at='2026-11-15',
                               status='read', note='test only')], records=[row])


class EvidenceTests(unittest.TestCase):
    def test_unknown_date_and_purchase_report_are_allowed(self):
        data = fixture()
        self.assertEqual(evidence.validate(data, public=True), [])
        summary = evidence.summarize(data)
        self.assertEqual(summary['verified_own_product_purchases'], 0)
        self.assertEqual(summary['original_payment_record_counts'], {'self_reported_purchase': 1})

    def test_snippets_and_generated_text_do_not_become_original_evidence(self):
        for field, value in [('access', 'snippet'), ('observation', 'synthetic'),
                             ('observation', 'analyst_hypothesis')]:
            with self.subTest(value=value):
                data = fixture()
                data['records'][0][field] = value
                self.assertTrue(evidence.validate(data))

    def test_payment_requires_verification_and_actual_observation(self):
        data = fixture()
        row = data['records'][0]
        row['payment'].update(kind='verified_purchase', target='own_product')
        self.assertTrue(evidence.validate(data))
        row['payment']['verification'] = 'material:orders-redacted#TEST-1'
        self.assertTrue(evidence.validate(data))
        row['observation'] = 'observed_behavior'
        self.assertEqual(evidence.validate(data), [])
        self.assertEqual(evidence.summarize(data)['verified_own_product_purchases'], 1)
        self.assertTrue(evidence.validate(data, public=True))

    def test_vendor_claim_cannot_be_a_customer_purchase(self):
        data = fixture()
        data['records'][0]['observation'] = 'vendor_claim'
        self.assertTrue(evidence.validate(data))
        data['records'][0]['payment']['kind'] = 'listed_price'
        self.assertEqual(evidence.validate(data), [])
        self.assertEqual(evidence.summarize(data)['verified_own_product_purchases'], 0)

    def test_deduplication_preserves_shared_discussion(self):
        data = fixture()
        other = deepcopy(data['records'][0])
        data['records'].append(other)
        self.assertTrue(any('duplicate id' in e for e in evidence.validate(data)))
        other['id'] = 'TEST-2'
        self.assertTrue(any('same source locator' in e for e in evidence.validate(data)))
        other.update(locator='second comment', subject_id='author-2')
        self.assertEqual(evidence.validate(data), [])
        summary = evidence.summarize(data)
        self.assertEqual(summary['user_groups'], 1)
        self.assertEqual(summary['source_subject_ids'], 2)

    def test_historical_records_are_not_fresh_reads(self):
        data = fixture()
        row = data['records'][0]
        row.update(access='prior_record', origin='historical')
        self.assertEqual(evidence.validate(data), [])
        summary = evidence.summarize(data)
        self.assertEqual(summary['included_historical_records'], 1)
        self.assertEqual(summary['original_user_records'], 0)
        self.assertEqual(summary['original_payment_record_counts'], {})
        row['origin'] = 'fresh'
        self.assertTrue(evidence.validate(data))

    def test_unknown_and_future_dates_stay_visible(self):
        data = fixture()
        row = data['records'][0]
        row['date_note'] = None
        self.assertTrue(evidence.validate(data))
        row['published_at'] = '2026-11-16'
        self.assertTrue(evidence.validate(data))
        row['published_at'] = '20261115'
        self.assertTrue(evidence.validate(data))

    def test_invalid_types_return_errors_instead_of_crashing(self):
        for field in ['access', 'origin', 'status', 'observation', 'payment']:
            for value in [[], {}, 42]:
                with self.subTest(field=field, value=value):
                    data = fixture()
                    data['records'][0][field] = value
                    self.assertTrue(evidence.validate(data))
        for scope, field in [('top', 'mode'), ('payment', 'target'), ('payment', 'kind'), ('search', 'status')]:
            data = fixture()
            obj = data if scope == 'top' else data['searches'][0] if scope == 'search' else data['records'][0]['payment']
            obj[field] = []
            self.assertTrue(evidence.validate(data))

    def test_offline_and_empty_live_search_claims_are_rejected(self):
        data = fixture()
        data['mode'] = 'offline'
        self.assertTrue(evidence.validate(data))
        data['searches'][0]['status'] = 'not_run'
        self.assertEqual(evidence.validate(data), [])
        data['mode'] = 'live'
        self.assertTrue(evidence.validate(data))

    def test_csv_formula_prefixes_and_unicode_roundtrip(self):
        for text in ['=1+1', '\t@SUM(A1)', '\ufeff +1', '\u200b-1', '\n=HYPERLINK("x")']:
            self.assertTrue(evidence.csv_safe(text).startswith("'"))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'out.csv'
            data = fixture()
            data['records'][0]['summary'] = '中文，comma, "quote"\nnewline'
            evidence.export_csv(data['records'], target)
            with target.open(encoding='utf-8-sig', newline='') as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows[0]['summary'], data['records'][0]['summary'])

    def test_cli_does_not_overwrite_input_or_export_invalid_ledger(self):
        with tempfile.TemporaryDirectory() as folder:
            src, dest = Path(folder) / 'input.json', Path(folder) / 'out.csv'
            content = json.dumps(fixture())
            src.write_text(content, encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), str(src), '--csv', str(src)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(src.read_text(encoding='utf-8'), content)
            data = fixture()
            data['records'][0]['access'] = 'snippet'
            src.write_text(json.dumps(data), encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), str(src), '--csv', str(dest)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(dest.exists())


if __name__ == '__main__':
    unittest.main()
