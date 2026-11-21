"""Offline regression from public OneNote reports; pricing/usage is an explicit scenario."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import business
import evidence

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/evidence.py'
FIXTURES = ROOT / 'tests/fixtures'


def real_ledger():
    return json.loads((FIXTURES / 'onenote-field-20261121.json').read_text(encoding='utf-8'))


def scenario(limited=False):
    config = json.loads((FIXTURES / 'onenote-cost-20261121.json').read_text(encoding='utf-8'))
    if limited:
        config.update(billing='credits', period='100-task credit pack (assumed)', heavy_tasks=100)
    return config


def test_card(ref='E680', limited=True, migration=''):
    return ('# Isolated field replay; not a validated product\n\n## 卖点\n\n'
            '| 卖点 ID | 卖点 | 证据 ID |\n| --- | --- | --- |\n'
            f'| C1 | 把 OneNote XPS 打印内容转换为 PNG 后在 Obsidian 中显示（拟议改善） | {ref} |\n\n'
            + migration + '\n## 成本\n\n```unit-economics\n'
            + json.dumps(scenario(limited), ensure_ascii=False) + '\n```\n')


class FieldReplayTests(unittest.TestCase):
    def test_valid_claim_traces_to_the_actual_user_report(self):
        data = real_ledger()
        self.assertEqual(evidence.validate(data, public=True), [])
        result = business.lint_business(data, test_card(), public=True)
        self.assertEqual(result['errors'], [])
        trace = result['claim_trace'][0]
        self.assertEqual(trace['claim_id'], 'C1')
        self.assertEqual(trace['evidence'][0]['id'], 'E680')
        self.assertEqual(trace['evidence'][0]['source'], 'https://github.com/obsidianmd/obsidian-importer/issues/680')
        self.assertEqual(trace['evidence'][0]['resolution'], 'unresolved')

    def test_current_claim_cannot_reuse_a_fixed_original_example(self):
        data = real_ledger()
        self.assertEqual(evidence.validate(data), [])  # Retain the fixed report as background.
        result = business.lint_business(data, test_card('E630'))
        self.assertTrue(any('RESOLVED_NEED' in error for error in result['errors']))
        # It may still serve as counterevidence, with a distinct user source for the response.
        migration = ('## 迁移理由\n\n| 反例 ID | 迁移理由 | 证据 ID |\n| --- | --- | --- |\n'
                     '| E630 | 不再以已修复 OCR 样例为缺口；仅讨论另一用户的 XPS 请求 | E680 |\n')
        self.assertEqual(business.lint_business(data, test_card(migration=migration))['errors'], [])

    def test_unknown_or_vendor_source_cannot_support_the_same_claim(self):
        for ref in ('E999', 'V01'):
            with self.subTest(ref=ref):
                result = business.lint_business(real_ledger(), test_card(ref))
                self.assertTrue(any('ORPHAN_CLAIM' in error for error in result['errors']))

    def test_real_price_snapshot_and_assumed_usage_block_unlimited_plan(self):
        result = business.lint_business(real_ledger(), test_card(limited=False))
        economics = result['economics']
        self.assertEqual(Decimal(economics['developer_model_cost_per_task']), Decimal('0.04'))
        self.assertEqual(Decimal(economics['base_contribution']), Decimal('-33.75'))
        self.assertEqual(Decimal(economics['stress_contribution']), Decimal('-34.2'))
        self.assertTrue(any('NEGATIVE_UNLIMITED_MARGIN' in error for error in result['errors']))

    def test_resolution_requires_valid_state_and_sourced_fix_explanation(self):
        for value in (None, [], {}, 'closed'):
            data = real_ledger()
            data['records'][0]['resolution'] = value
            self.assertTrue(evidence.validate(data))
        data = real_ledger()
        data['records'][1]['counterevidence'] = None
        self.assertTrue(evidence.validate(data))
        legacy = deepcopy(data)
        legacy['records'][1].pop('resolution')
        self.assertEqual(evidence.validate(legacy), [])

    def test_cli_replays_success_and_blocks_before_writing_failure_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            ledger = target / 'evidence.json'
            ledger.write_text(json.dumps(real_ledger(), ensure_ascii=False), encoding='utf-8')
            cases = [('supported', 'E680', True, 0), ('fixed', 'E630', True, 1),
                     ('vendor', 'V01', True, 1), ('orphan', 'E999', True, 1),
                     ('unlimited', 'E680', False, 1)]
            for name, ref, limited, code in cases:
                opp, summary, csv = [target / (name + suffix) for suffix in ('.md', '.json', '.csv')]
                opp.write_text(test_card(ref, limited), encoding='utf-8')
                run = subprocess.run([sys.executable, '-X', 'utf8', str(SCRIPT), str(ledger),
                                      '--opportunities', str(opp), '--strict-warnings', '--public',
                                      '--summary', str(summary), '--csv', str(csv)],
                                     capture_output=True, text=True, encoding='utf-8')
                with self.subTest(case=name):
                    self.assertEqual(run.returncode, code, run.stderr)
                    self.assertEqual(summary.exists(), code == 0)
                    self.assertEqual(csv.exists(), code == 0)
                    if code == 0:
                        saved = json.loads(summary.read_text(encoding='utf-8'))
                        self.assertEqual(saved['business_check']['claim_trace'][0]['evidence'][0]['id'], 'E680')


if __name__ == '__main__':
    unittest.main()
