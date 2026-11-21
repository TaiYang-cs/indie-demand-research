"""Validate evidence; optionally check opportunity references, counterevidence and unit economics."""
import argparse
from collections import Counter
import csv
from datetime import date
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

KINDS = {'none', 'listed_price', 'budget', 'intent', 'self_reported_purchase',
         'verified_purchase', 'verified_renewal', 'verified_refund'}
TEXT = {'id', 'source', 'locator', 'channel', 'accessed_at', 'access', 'origin',
        'group_id', 'observation', 'status', 'reason', 'summary', 'limitation'}
OPTIONAL_TEXT = {'language', 'published_at', 'date_note', 'subject_id', 'job',
                 'pain', 'consequence', 'alternative', 'alternative_result', 'counterevidence'}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except (ValueError, TypeError):
        return False


def valid_source(value, public=False):
    if not isinstance(value, str):
        return False
    if value.startswith('material:'):
        return not public and nonempty(value[9:])
    try:
        url = urlsplit(value)
        return url.scheme in {'http', 'https'} and bool(url.hostname) and not url.username and not url.password
    except ValueError:
        return False


def validate(data, public=False):
    errors = []
    if not isinstance(data, dict):
        return ['root must be an object']
    if data.get('schema_version') != '1.0':
        errors.append('schema_version must be 1.0')
    for key in ['run_id', 'product', 'audience', 'scope']:
        if not nonempty(data.get(key)):
            errors.append(f'{key} must be a nonempty string')
    if not valid_date(data.get('as_of')):
        errors.append('as_of must be YYYY-MM-DD')
    if data.get('mode') not in ('live', 'mixed', 'offline'):
        errors.append('mode must be live, mixed or offline')
    searches = data.get('searches')
    if not isinstance(searches, list):
        errors.append('searches must be a list')
        searches = []
    for index, search in enumerate(searches):
        path = f'searches[{index}]'
        if not isinstance(search, dict):
            errors.append(f'{path} must be an object'); continue
        for key in ['channel', 'query', 'note']:
            if not nonempty(search.get(key)):
                errors.append(f'{path}.{key} must be a nonempty string')
        if search.get('status') not in ('read', 'partial', 'blocked', 'no_results', 'not_run'):
            errors.append(f'{path}.status is invalid')
        if not valid_date(search.get('searched_at')):
            errors.append(f'{path}.searched_at must be YYYY-MM-DD')
        elif valid_date(data.get('as_of')) and search['searched_at'] > data['as_of']:
            errors.append(f'{path}.searched_at is after as_of')
        if data.get('mode') == 'offline' and search.get('status') != 'not_run':
            errors.append(f'{path}: offline mode cannot claim an executed search')
    if data.get('mode') in ('live', 'mixed') and not any(s.get('status') in ('read', 'partial', 'blocked', 'no_results') for s in searches if isinstance(s, dict)):
        errors.append('live/mixed mode requires at least one executed search attempt')
    records = data.get('records')
    if not isinstance(records, list):
        return errors + ['records must be a list']
    ids, locations = set(), set()
    for index, row in enumerate(records):
        path = f'records[{index}]'
        if not isinstance(row, dict):
            errors.append(f'{path} must be an object'); continue
        for key in sorted(TEXT):
            if not nonempty(row.get(key)):
                errors.append(f'{path}.{key} must be a nonempty string')
        for key in sorted(OPTIONAL_TEXT):
            if key not in row or (row[key] is not None and not nonempty(row[key])):
                errors.append(f'{path}.{key} must be null or a nonempty string')
        record_id = row.get('id')
        if isinstance(record_id, str):
            if record_id in ids: errors.append(f'{path}: duplicate id {record_id}')
            ids.add(record_id)
        for key in ['published_at', 'accessed_at']:
            value = row.get(key)
            if key == 'published_at' and value is None:
                if not nonempty(row.get('date_note')):
                    errors.append(f'{path}: unknown publication date needs date_note')
                continue
            if not valid_date(value):
                errors.append(f'{path}.{key} must be YYYY-MM-DD')
            elif valid_date(data.get('as_of')) and value > data['as_of']:
                errors.append(f'{path}.{key} is after as_of')
        if valid_date(row.get('published_at')) and valid_date(row.get('accessed_at')) and row['published_at'] > row['accessed_at']:
            errors.append(f'{path}: published_at is after accessed_at')
        if not valid_source(row.get('source'), public):
            errors.append(f'{path}.source must be a permitted source locator')
        if row.get('access') not in ('primary', 'snippet', 'prior_record'):
            errors.append(f'{path}.access is invalid')
        if row.get('origin') not in ('fresh', 'rechecked', 'historical'):
            errors.append(f'{path}.origin is invalid')
        if (row.get('access') == 'prior_record') != (row.get('origin') == 'historical'):
            errors.append(f'{path}: historical origin and prior_record access must agree')
        if row.get('status') not in ('included', 'lead', 'excluded'):
            errors.append(f'{path}.status is invalid')
        if row.get('observation') not in ('user_report', 'vendor_claim', 'observed_behavior', 'analyst_hypothesis', 'synthetic'):
            errors.append(f'{path}.observation is invalid')
        if 'signals' in row:
            signals = row['signals']
            if not isinstance(signals, list) or any(s != 'free_alternative_sufficient' for s in signals) or len(signals) > 1:
                errors.append(f'{path}.signals must be [] or [free_alternative_sufficient]')
        if 'resolution' in row:
            if row['resolution'] not in ('unresolved', 'resolved', 'unknown'):
                errors.append(f'{path}.resolution must be unresolved/resolved/unknown')
            elif row['resolution'] == 'resolved' and not nonempty(row.get('counterevidence')):
                errors.append(f'{path}: resolved evidence needs a sourced explanation in counterevidence')
        if row.get('status') == 'included':
            if row.get('access') == 'snippet':
                errors.append(f'{path}: a snippet cannot be included as original evidence')
            if row.get('observation') in ('analyst_hypothesis', 'synthetic'):
                errors.append(f'{path}: hypotheses/synthetic text cannot be included as real evidence')
            if all(isinstance(row.get(k), str) for k in ['source', 'locator']):
                location = (row['source'].rstrip('/'), row['locator'])
                if location in locations:
                    errors.append(f'{path}: same source locator included twice; merge or exclude duplicate')
                locations.add(location)
        payment = row.get('payment')
        if not isinstance(payment, dict):
            errors.append(f'{path}.payment must be an object'); continue
        kind = payment.get('kind')
        if not isinstance(kind, str) or kind not in KINDS:
            errors.append(f'{path}.payment.kind is invalid'); continue
        if payment.get('target') not in ('none', 'own_product', 'alternative'):
            errors.append(f'{path}.payment.target is invalid')
        for key in ['details', 'verification']:
            if key not in payment or (payment[key] is not None and not nonempty(payment[key])):
                errors.append(f'{path}.payment.{key} must be null or nonempty text')
        if kind != 'none' and (payment.get('target') == 'none' or not nonempty(payment.get('details'))):
            errors.append(f'{path}: money signal needs target and details')
        if kind == 'none' and payment.get('target') != 'none':
            errors.append(f'{path}: no money signal must use target none')
        if kind.startswith('verified_'):
            if row.get('observation') != 'observed_behavior' or row.get('access') != 'primary':
                errors.append(f'{path}: verified payment needs observed_behavior and primary access')
            if not nonempty(payment.get('verification')):
                errors.append(f'{path}: verified payment needs an actual verification locator')
        elif payment.get('verification') is not None:
            errors.append(f'{path}: unverified signal must not carry verification')
        if row.get('observation') == 'vendor_claim' and kind not in {'none', 'listed_price'}:
            errors.append(f'{path}: vendor claims are not buyer payment evidence')
        if public:
            blob = json.dumps(row, ensure_ascii=False)
            if 'material:' in blob or ':\\' in blob or '/Users/' in blob or '/home/' in blob:
                errors.append(f'{path}: public export contains a private material/path locator')
    return errors


def summarize(data):
    included = [r for r in data['records'] if r['status'] == 'included']
    direct = [r for r in included if r['access'] == 'primary']
    user = [r for r in direct if r['observation'] in {'user_report', 'observed_behavior'}]
    return {
        'run_id': data['run_id'], 'records': len(data['records']),
        'status_counts': dict(Counter(r['status'] for r in data['records'])),
        'included_original_records': len(direct),
        'included_historical_records': sum(r['access'] == 'prior_record' for r in included),
        'original_user_records': len(user),
        'user_groups': len({r['group_id'] for r in user}),
        'source_subject_ids': len({r['subject_id'] for r in user if r['subject_id']}),
        'unknown_subject_records': sum(r['subject_id'] is None for r in user),
        'payment_record_counts': dict(Counter(r['payment']['kind'] for r in included)),
        'original_payment_record_counts': dict(Counter(r['payment']['kind'] for r in direct)),
        'verified_own_product_purchases': sum(r['access'] == 'primary' and r['payment']['kind'] in {'verified_purchase', 'verified_renewal'} and r['payment']['target'] == 'own_product' for r in included),
        'note': 'Record counts are not market size, conversion, unique people or profit. Human source verification is still required.',
    }


def csv_safe(value):
    if value is None:
        return ''
    text = str(value)
    probe = text.lstrip('\ufeff\u200b\u200c\u200d\u2060 \t\r\n')
    return "'" + text if probe.startswith(('=', '+', '-', '@')) else text


def export_csv(records, target):
    fields = ['id', 'status', 'channel', 'language', 'published_at', 'date_note', 'accessed_at',
              'access', 'origin', 'group_id', 'subject_id', 'observation', 'summary', 'job',
              'pain', 'consequence', 'alternative', 'alternative_result', 'payment_kind',
              'payment_target', 'payment_details', 'payment_verification', 'counterevidence',
              'limitation', 'reason', 'source', 'locator']
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in records:
            flat = dict(row)
            flat.update({f'payment_{k}': v for k, v in row['payment'].items()})
            writer.writerow({key: csv_safe(flat.get(key)) for key in fields})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger', type=Path)
    parser.add_argument('--public', action='store_true', help='Reject private material/path locators')
    parser.add_argument('--csv', type=Path)
    parser.add_argument('--summary', type=Path)
    parser.add_argument('--opportunities', type=Path, help='Check a Gate 3 Markdown card against evidence and costs')
    parser.add_argument('--strict-warnings', action='store_true', help='Block on unresolved migration warnings (exit 2)')
    args = parser.parse_args()
    paths = [p.resolve() for p in [args.ledger, args.opportunities, args.csv, args.summary] if p]
    if len(paths) != len(set(paths)):
        parser.error('Input and output paths must be distinct')
    if args.strict_warnings and not args.opportunities:
        parser.error('--strict-warnings requires --opportunities')
    try:
        from business import lint_business, strict_json
        data = strict_json(args.ledger.read_text(encoding='utf-8-sig'))
        errors = validate(data, public=args.public)
        if errors:
            for error in errors: print(error, file=sys.stderr)
            return 1
        summary = summarize(data)
        if args.opportunities:
            result = lint_business(data, args.opportunities.read_text(encoding='utf-8-sig'), public=args.public)
            for error in result['errors']:
                print(error, file=sys.stderr)
            for warning in result['warnings']:
                print(warning, file=sys.stderr)
            # Validate all artifacts before any export; a failing card cannot create a success summary.
            if result['errors']:
                return 1
            if args.strict_warnings and result['warnings']:
                return 2
            summary['business_check'] = result
        if args.csv: export_csv(data['records'], args.csv)
        if args.summary:
            args.summary.parent.mkdir(parents=True, exist_ok=True)
            args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f'Cannot process ledger: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
