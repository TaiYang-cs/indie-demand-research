"""Behavioral checks for cross-document claims, counterevidence and cost thresholds."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import business
from test_evidence import fixture

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/evidence.py'


def cost_fixture():
    return {
        'currency': 'USD', 'period': 'month', 'billing': 'monthly_unlimited',
        'price': 20, 'heavy_tasks': 100, 'payment_fee_rate': 0.05, 'payment_fixed_fee': 0.3,
        'other_cost_per_task': 0.01, 'fixed_cost_per_customer': 1, 'acquisition_cost_per_customer': 2,
        'basis': 'Synthetic scenario only: token/usage/fee/CAC assumptions, not a live price or observed market.',
        'models': [{'name': 'fixture-model', 'calls_per_task': 2, 'input_tokens': 1000,
                    'output_tokens': 500, 'cache_read_tokens': 2000, 'cache_write_tokens': 100,
                    'input_rate': 2, 'output_rate': 4, 'cache_read_rate': 0.2, 'cache_write_rate': 0.5,
                    'payer': 'developer', 'source': 'Explicit synthetic test assumption', 'as_of': '2026-11-15'}],
    }


def card(config=None, refs='TEST-1', response=''):
    return ('# Test-only card\n\n## 卖点\n\n| 卖点 ID | 卖点 | 证据 ID |\n'
            '| --- | --- | --- |\n| C1 | Test claim, not a real market finding | ' + refs + ' |\n\n'
            + response + '\n## 成本\n\n```unit-economics\n'
            + json.dumps(cost_fixture() if config is None else config) + '\n```\n')


def counter_fixture():
    data = fixture()
    row = deepcopy(data['records'][0])
    row.update(id='TEST-2', locator='different comment', subject_id='other-author',
               alternative_result='免费版足够用', signals=['free_alternative_sufficient'])
    data['records'].append(row)
    return data


class BusinessTests(unittest.TestCase):
    def test_shipped_card_template_can_be_completed_without_rewriting_its_structure(self):
        template = (SCRIPT.parents[1] / 'templates/opportunity-brief.md').read_text(encoding='utf-8')
        completed = re.sub(r'```unit-economics\n.*?\n```',
                           '```unit-economics\n' + json.dumps(cost_fixture()) + '\n```', template, flags=re.DOTALL)
        completed = completed.replace('E01', 'TEST-1').replace('E02', 'TEST-2').replace('E03', 'TEST-1')
        result = business.lint_business(counter_fixture(), completed)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['warnings'], [])

    def test_costs_match_hand_calculation_with_cache_and_multiple_calls(self):
        report, errors = business.unit_economics(cost_fixture(), '2026-11-15')
        self.assertEqual(errors, [])
        self.assertEqual(Decimal(report['developer_model_cost_per_task']), Decimal('0.0089'))
        self.assertEqual(Decimal(report['base_contribution']), Decimal('15.81'))
        self.assertEqual(Decimal(report['stress_contribution']), Decimal('14.06'))
        self.assertEqual(Decimal(report['after_cac_contribution']), Decimal('12.06'))
        self.assertEqual(Decimal(report['after_50_cac_scenario']), Decimal('-35.94'))

    def test_unlimited_loss_blocks_and_renaming_plan_does_not_bypass(self):
        config = cost_fixture()
        config['heavy_tasks'] = 10000
        result = business.lint_business(fixture(), card(config))
        self.assertTrue(any('NEGATIVE_UNLIMITED_MARGIN' in error for error in result['errors']))
        config['billing'] = 'credits'
        result = business.lint_business(fixture(), card(config))
        self.assertTrue(any('NEGATIVE_MARGIN' in error for error in result['errors']))

    def test_cache_failure_can_kill_a_plan_that_is_profitable_at_base(self):
        config = cost_fixture()
        config.update(price=4, heavy_tasks=100)
        result = business.lint_business(fixture(), card(config))
        self.assertGreater(Decimal(result['economics']['base_contribution']), 0)
        self.assertLess(Decimal(result['economics']['stress_contribution']), 0)
        self.assertTrue(any('NEGATIVE_UNLIMITED_MARGIN' in error for error in result['errors']))

    def test_byok_shows_customer_cost_and_keeps_remaining_costs(self):
        config = cost_fixture()
        config['billing'] = 'byok'
        config['models'][0]['payer'] = 'customer'
        report, errors = business.unit_economics(config, '2026-11-15')
        self.assertEqual(errors, [])
        self.assertEqual(Decimal(report['developer_model_cost_per_task']), 0)
        self.assertEqual(Decimal(report['customer_model_cost_per_task']), Decimal('0.0089'))
        self.assertEqual(Decimal(report['stress_contribution']), Decimal('15.7'))
        config['billing'] = 'monthly_unlimited'
        with self.assertRaises(ValueError):
            business.unit_economics(config, '2026-11-15')

    def test_non_ai_zero_marginal_cost_needs_explicit_empty_models(self):
        config = cost_fixture()
        config.update(models=[], other_cost_per_task=0)
        report, errors = business.unit_economics(config, '2026-11-15')
        self.assertEqual(errors, [])
        self.assertIsNone(report['stress_break_even_tasks'])
        config['acquisition_cost_per_customer'] = 50
        _, errors = business.unit_economics(config, '2026-11-15')
        self.assertTrue(any('CAC_INVERSION' in error for error in errors))

    def test_unknown_invalid_or_nonfinite_inputs_do_not_become_zero(self):
        for value in [None, True, '0', -1, float('nan'), float('inf')]:
            config = cost_fixture()
            config['other_cost_per_task'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                business.unit_economics(config, '2026-11-15')
        for update in [{'heavy_tasks': 1.5}, {'payment_fee_rate': 1}, {'price': 0}, {'typo_fee': 0}]:
            config = cost_fixture()
            config.update(update)
            with self.subTest(update=update), self.assertRaises(ValueError):
                business.unit_economics(config, '2026-11-15')
        config = cost_fixture()
        config['models'][0]['as_of'] = '2026-11-16'
        with self.assertRaises(ValueError):
            business.unit_economics(config, '2026-11-15')

    def test_claims_require_all_refs_to_be_current_included_user_evidence(self):
        self.assertEqual(business.lint_business(fixture(), card())['errors'], [])
        self.assertTrue(business.lint_business(fixture(), card(refs='TEST-1, missing'))['errors'])
        for change in [{'status': 'excluded'}, {'status': 'lead'}, {'observation': 'vendor_claim'},
                       {'observation': 'synthetic'}, {'access': 'snippet'},
                       {'access': 'prior_record', 'origin': 'historical'}]:
            data = fixture()
            data['records'][0].update(change)
            with self.subTest(change=change):
                self.assertTrue(any('ORPHAN_CLAIM' in error for error in business.lint_business(data, card())['errors']))

    def test_free_counterevidence_requires_separate_sourced_migration_response(self):
        data = counter_fixture()
        result = business.lint_business(data, card())
        self.assertEqual(result['errors'], [])
        self.assertTrue(any('MIGRATION_GAP' in warning for warning in result['warnings']))
        response = ('## 迁移理由\n\n| 反例 ID | 迁移理由 | 证据 ID |\n| --- | --- | --- |\n'
                    '| TEST-2 | Different target task in this test scenario | TEST-1 |\n')
        result = business.lint_business(data, card(response=response))
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['warnings'], [])
        bad = response.replace('| TEST-1 |', '| TEST-2 |')
        self.assertTrue(business.lint_business(data, card(response=bad))['errors'])
        data['records'][0]['observation'] = 'vendor_claim'
        self.assertTrue(business.lint_business(data, card(response=response))['errors'])

    def test_obvious_free_phrases_warn_without_changing_evidence(self):
        data = counter_fixture()
        data['records'][1].pop('signals')
        before = deepcopy(data)
        self.assertTrue(business.lint_business(data, card())['warnings'])
        self.assertEqual(data, before)
        data['records'][1]['alternative_result'] = 'free tier is enough'
        self.assertTrue(business.lint_business(data, card())['warnings'])
        data['records'][1]['alternative_result'] = 'free tier is not enough'
        self.assertEqual(business.lint_business(data, card())['warnings'], [])

    def test_bad_table_or_fake_claims_inside_code_do_not_pass(self):
        original = card()
        bad_cards = [original.replace('TEST-1 |', '|'),
                     original.replace('## 卖点', '## Other'),
                     original.replace('## 成本', 'Unstructured additional claim\n\n## 成本'),
                     original.replace('| C1 |', '| C1 |\n| C1 | duplicate | TEST-1 |'),
                     '```markdown\n' + original.split('## 成本')[0] + '\n```\n## 成本' + original.split('## 成本')[1]]
        for markdown in bad_cards:
            with self.subTest(markdown=markdown[:80]):
                self.assertTrue(business.lint_business(fixture(), markdown)['errors'])
        escaped = original.replace('Test claim,', 'Task A \\| B,')
        self.assertEqual(business.lint_business(fixture(), escaped)['errors'], [])

    def test_duplicate_cost_blocks_keys_and_nonfinite_json_are_rejected(self):
        original = card()
        cases = [original + original[original.index('```unit-economics'):],
                 original.replace('"price": 20', '"price": 20, "price": 200'),
                 original.replace('"price": 20', '"price": NaN'), original[:-4]]
        for markdown in cases:
            self.assertTrue(business.lint_business(fixture(), markdown)['errors'])

    def test_cli_strict_warning_blocks_all_exports_and_preserves_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            ledger, opp, summary, csv = [Path(folder) / name for name in ('evidence.json', 'opportunities.md', 'check.json', 'evidence.csv')]
            ledger.write_text(json.dumps(counter_fixture()), encoding='utf-8')
            original = card()
            opp.write_text(original, encoding='utf-8')
            cmd = [sys.executable, '-X', 'utf8', str(SCRIPT), str(ledger), '--opportunities', str(opp),
                   '--summary', str(summary), '--csv', str(csv)]
            result = subprocess.run([*cmd, '--strict-warnings'], capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(summary.exists())
            self.assertFalse(csv.exists())
            self.assertEqual(opp.read_text(encoding='utf-8'), original)
            result = subprocess.run(cmd, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(summary.read_text(encoding='utf-8'))['business_check']['warnings'])
            result = subprocess.run([sys.executable, str(SCRIPT), str(ledger), '--opportunities', str(opp),
                                     '--summary', str(opp)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(opp.read_text(encoding='utf-8'), original)

    def test_cli_negative_costs_cannot_create_success_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            ledger, opp, summary = [Path(folder) / name for name in ('evidence.json', 'opportunities.md', 'check.json')]
            ledger.write_text(json.dumps(fixture()), encoding='utf-8')
            config = cost_fixture()
            config['heavy_tasks'] = 10000
            opp.write_text(card(config), encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), str(ledger), '--opportunities', str(opp),
                                     '--strict-warnings', '--summary', str(summary)], capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(summary.exists())
            self.assertIn(b'NEGATIVE_UNLIMITED_MARGIN', result.stderr)


if __name__ == '__main__':
    unittest.main()
