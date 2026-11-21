"""Static claim/reference checks and explicit unit-economics scenarios, not fact verification."""
from datetime import date
from decimal import Decimal
import json
import math
import re


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'duplicate JSON key: {key}')
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f'non-finite JSON number: {value}')

    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def document_parts(markdown):
    """Ignore ordinary fences; only one explicit cost fence is accepted."""
    visible, costs, body = [], [], []
    fence = None
    for line in markdown.splitlines():
        match = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if fence:
            char, length, info = fence
            if match and match[1][0] == char and len(match[1]) >= length and not match[2].strip():
                if info == 'unit-economics':
                    costs.append('\n'.join(body))
                fence, body = None, []
            else:
                body.append(line)
            visible.append('')
        elif match:
            fence = (match[1][0], len(match[1]), match[2].strip())
            visible.append('')
        else:
            visible.append(line)
    if fence:
        raise ValueError('Unclosed Markdown fence')
    if len(costs) != 1:
        raise ValueError('Exactly one unit-economics fenced JSON block is required')
    return '\n'.join(visible), strict_json(costs[0])


def table_section(markdown, title, headers, required=False):
    pattern = rf'^## {re.escape(title)}\s*$'
    matches = list(re.finditer(pattern, markdown, re.MULTILINE))
    if not matches and not required:
        return []
    if len(matches) != 1:
        raise ValueError(f'Exactly one ## {title} section is required')
    rest = markdown[matches[0].end():]
    section = re.split(r'^#{1,2} ', rest, maxsplit=1, flags=re.MULTILINE)[0]
    lines = [line.strip() for line in section.splitlines() if line.strip()]

    def cells(line):
        if not line.startswith('|') or not line.endswith('|'):
            raise ValueError(f'## {title}: use only the documented table; move prose to another section')
        result = [cell.strip().replace('\\|', '|') for cell in re.split(r'(?<!\\)\|', line[1:-1])]
        if len(result) != len(headers):
            raise ValueError(f'## {title}: expected {len(headers)} cells per row')
        return result

    if len(lines) < 3 or cells(lines[0]) != headers:
        raise ValueError(f'## {title}: expected header {headers} and at least one row')
    if not all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells(lines[1])):
        raise ValueError(f'## {title}: missing table separator')
    rows = [cells(line) for line in lines[2:]]
    if any(not all(row) for row in rows):
        raise ValueError(f'## {title}: empty cells are not allowed')
    return rows


def free_sufficient(row):
    if 'free_alternative_sufficient' in row.get('signals', []):
        return True
    text = ' '.join(row.get(key) or '' for key in ('counterevidence', 'alternative_result', 'summary')).casefold()
    return bool(re.search(r'(?:免费版|免费方案)\s*(?:已经|完全|已)?\s*(?:足够|够用)|'
                          r'free (?:tier|plan|version)\s+(?:is\s+)?(?:already\s+)?(?:enough|sufficient)', text))


def unit_economics(config, as_of):
    """All costs are per declared billing period; Decimal avoids threshold rounding."""
    numeric = ('price', 'heavy_tasks', 'payment_fee_rate', 'payment_fixed_fee',
               'other_cost_per_task', 'fixed_cost_per_customer', 'acquisition_cost_per_customer')
    required = {'currency', 'period', 'billing', 'basis', 'models', *numeric}
    if not isinstance(config, dict) or set(config) != required:
        raise ValueError(f'unit-economics keys must be exactly: {sorted(required)}')
    for key in ('currency', 'period', 'basis'):
        if not isinstance(config[key], str) or not config[key].strip():
            raise ValueError(f'unit-economics.{key} must be nonempty text')
    if config['billing'] not in ('monthly_unlimited', 'credits', 'byok', 'one_time'):
        raise ValueError('unit-economics.billing must be monthly_unlimited/credits/byok/one_time')

    def number(obj, key, integer=False, minimum=0):
        value = obj[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f'{key} must be a finite number, not null/text/bool')
        if value < minimum or (integer and (not isinstance(value, int))):
            raise ValueError(f'{key} must be {"an integer" if integer else "a number"} >= {minimum}')
        return Decimal(str(value))

    values = {key: number(config, key, integer=(key == 'heavy_tasks'), minimum=(1 if key == 'heavy_tasks' else 0))
              for key in numeric}
    if values['price'] <= 0 or values['payment_fee_rate'] >= 1:
        raise ValueError('price must be positive; payment_fee_rate must be in [0, 1)')
    if not isinstance(config['models'], list):
        raise ValueError('unit-economics.models must be a list; [] means no metered model, explain in basis')
    pairs = [('input_tokens', 'input_rate'), ('output_tokens', 'output_rate'),
             ('cache_read_tokens', 'cache_read_rate'), ('cache_write_tokens', 'cache_write_rate')]
    model_fields = {'name', 'calls_per_task', 'payer', 'source', 'as_of', *[key for pair in pairs for key in pair]}
    totals = {'developer': Decimal(0), 'customer': Decimal(0)}
    cold = dict(totals)
    breakdown, names = [], set()
    for model in config['models']:
        if not isinstance(model, dict) or set(model) != model_fields:
            raise ValueError(f'Each model must have exactly: {sorted(model_fields)}')
        for key in ('name', 'source'):
            if not isinstance(model[key], str) or not model[key].strip():
                raise ValueError(f'model.{key} must be nonempty text')
        if model['name'] in names:
            raise ValueError('Model names must be unique; name separate call types explicitly')
        names.add(model['name'])
        if model['payer'] not in ('developer', 'customer'):
            raise ValueError('model.payer must be developer or customer')
        if model['payer'] == 'customer' and config['billing'] != 'byok':
            raise ValueError('Customer-paid model costs require billing=byok')
        try:
            if date.fromisoformat(model['as_of']).isoformat() != model['as_of'] or model['as_of'] > as_of:
                raise ValueError('model rate date must be YYYY-MM-DD and no later than ledger.as_of')
        except (TypeError, ValueError):
            raise ValueError('model rate date must be YYYY-MM-DD and no later than ledger.as_of') from None
        calls = number(model, 'calls_per_task', integer=True, minimum=1)
        count = {key: number(model, key, integer=key.endswith('_tokens')) for key in model_fields
                 if key.endswith(('_tokens', '_rate'))}
        cost = sum((count[token] * count[rate] for token, rate in pairs), Decimal(0)) * calls / 1000000
        cold_cost = ((count['input_tokens'] + count['cache_read_tokens'] + count['cache_write_tokens']) * count['input_rate']
                     + count['output_tokens'] * count['output_rate']) * calls / 1000000
        totals[model['payer']] += cost
        cold[model['payer']] += max(cost, cold_cost)
        breakdown.append({'name': model['name'], 'payer': model['payer'], 'cost_per_task': str(cost),
                          'uncached_cost_per_task': str(cold_cost)})
    price, tasks = values['price'], values['heavy_tasks']
    task_cost = totals['developer'] + values['other_cost_per_task']
    stress_task = cold['developer'] + values['other_cost_per_task']

    def contribution(per_task, fee):
        return price * (1 - fee) - values['payment_fixed_fee'] - tasks * per_task - values['fixed_cost_per_customer']

    base = contribution(task_cost, values['payment_fee_rate'])
    stress_fee = max(values['payment_fee_rate'], Decimal('0.10'))
    stressed = contribution(stress_task, stress_fee)
    headroom = price * (1 - stress_fee) - values['payment_fixed_fee'] - values['fixed_cost_per_customer']
    report = {'currency': config['currency'], 'period': config['period'], 'billing': config['billing'],
              'basis': config['basis'], 'models': breakdown,
              'developer_model_cost_per_task': str(totals['developer']),
              'customer_model_cost_per_task': str(totals['customer']),
              'heavy_tasks': str(tasks), 'base_contribution': str(base),
              'cold_cache_contribution': str(contribution(stress_task, values['payment_fee_rate'])),
              'fee_5pct_contribution': str(contribution(task_cost, Decimal('0.05'))),
              'fee_10pct_contribution': str(contribution(task_cost, Decimal('0.10'))),
              'stress_contribution': str(stressed),
              'after_cac_contribution': str(stressed - values['acquisition_cost_per_customer']),
              'after_50_cac_scenario': str(stressed - 50),
              'stress_break_even_tasks': str(headroom / stress_task) if stress_task else None,
              'note': 'Scenario arithmetic, not audited gross profit, lifetime profit or market validation.'}
    errors = []
    if stressed < 0:
        if config['billing'] == 'monthly_unlimited':
            errors.append('NEGATIVE_UNLIMITED_MARGIN: reject unlimited subscription; use credits/limits or BYOK and recompute')
        else:
            errors.append('NEGATIVE_MARGIN: the proposed plan still loses money under heavy-use stress; rework and recompute')
    if stressed - values['acquisition_cost_per_customer'] < 0:
        errors.append('CAC_INVERSION: stress contribution does not cover declared acquisition cost')
    return report, errors


def lint_business(data, markdown, public=False):
    errors, warnings, economics, claim_trace = [], [], None, []
    try:
        visible, config = document_parts(markdown)
        claims = table_section(visible, '卖点', ['卖点 ID', '卖点', '证据 ID'], required=True)
        responses = table_section(visible, '迁移理由', ['反例 ID', '迁移理由', '证据 ID'])
    except ValueError as exc:
        return {'errors': [str(exc)], 'warnings': [], 'economics': None, 'claim_trace': []}
    records = {row['id']: row for row in data['records']}

    def user_refs(text, context, allow_resolved=False):
        refs = re.split(r'[,，\s]+', text.strip())
        if len(refs) != len(set(refs)):
            errors.append(f'{context}: duplicate evidence IDs')
        for ref in refs:
            row = records.get(ref)
            if not row or row['status'] != 'included' or row['access'] != 'primary' or row['observation'] not in ('user_report', 'observed_behavior'):
                errors.append(f'ORPHAN_CLAIM: {context}: {ref} needs included primary user/observed evidence, not vendor/history/snippet/synthetic')
            elif row.get('resolution') == 'resolved' and not allow_resolved:
                errors.append(f'RESOLVED_NEED: {context}: {ref} is resolved; use it as counterevidence, not a current unmet-need premise')
        return set(refs)

    seen = set()
    for claim_id, text, refs in claims:
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', claim_id) or claim_id in seen:
            errors.append(f'Invalid/duplicate claim ID: {claim_id}')
        seen.add(claim_id)
        user_refs(refs, claim_id)
        trace = []
        for ref in re.split(r'[,，\s]+', refs.strip()):
            row = records.get(ref)
            if row:
                trace.append({key: row.get(key, 'unknown' if key == 'resolution' else None)
                              for key in ('id', 'source', 'locator', 'accessed_at', 'status',
                                          'access', 'observation', 'resolution')})
            else:
                trace.append({'id': ref, 'source': None})
        claim_trace.append({'claim_id': claim_id, 'claim': text, 'evidence': trace})
    handled = set()
    for counter_ids, reason, refs in responses:
        counters = user_refs(counter_ids, 'migration counterevidence', allow_resolved=True)
        support = user_refs(refs, 'migration response')
        if not support - counters:
            errors.append('Migration response needs additional user evidence, not only the counterevidence itself')
        handled.update(counters)
    for row in data['records']:
        if row['status'] == 'included' and row['access'] == 'primary' and row['observation'] in ('user_report', 'observed_behavior'):
            if free_sufficient(row) and row['id'] not in handled:
                warnings.append(f'MIGRATION_GAP: {row["id"]}: 商业逻辑未闭环 — free alternative may be sufficient; add a sourced migration response or stop. Phrase detection is heuristic.')
    try:
        economics, cost_errors = unit_economics(config, data['as_of'])
        errors.extend(cost_errors)
    except (ValueError, OverflowError) as exc:
        errors.append(f'UNIT_ECONOMICS: {exc}')
    if public and any(token in markdown for token in ('material:', ':\\', '/Users/', '/home/')):
        errors.append('Public opportunity card contains a private material/path locator')
    return {'errors': errors, 'warnings': warnings, 'economics': economics, 'claim_trace': claim_trace}
