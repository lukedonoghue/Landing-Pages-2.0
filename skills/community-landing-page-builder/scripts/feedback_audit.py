#!/usr/bin/env python3
"""Check declared per-page feedback coverage and evidence, not design quality.

Minimal ledger (all hashes and observations must come from actual work):
{"schema_version":1,"source_fingerprint":"current check_gates snapshot fingerprint",
 "reviewer":{"mode":"self_review","task_id":"actual reviewer"},
 "pages":{"offer":"public/offer/index.html"},
 "checkpoints":[{"id":"C01","request":"Actual requested change","required":true,
   "source":{"path":"research/request.md","sha256":"actual hash"},
   "applies_to":["offer"],"resolutions":{"offer":{"status":"fixed",
     "reason":"What changed","observation":"What was actually observed",
     "evidence":[{"path":"build/observations.json","sha256":"actual hash"}]}}}]}

Other dispositions: open, input_dependent, optional, superseded, withdrawn,
retained. Input-dependent items need missing_input and next_action. Superseded
items need superseded_by. Closed decisions need observed, hash-bound evidence.
No ledger value authenticates the reviewer or proves pixels were inspected.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import check_gates

DISPOSITIONS = {'fixed', 'open', 'input_dependent', 'optional', 'superseded', 'withdrawn', 'retained'}
CLOSED = {'fixed', 'superseded', 'withdrawn', 'retained'}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def inside(root, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Expected a nonempty project-relative path')
    rel = Path(value)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError('Paths must be project-relative without traversal')
    if rel.name in {'credentials.json', 'secrets.json'}:
        raise ValueError('Private files cannot be evidence')
    cursor = root
    for part in rel.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError('Symlink evidence is not supported')
    return check_gates.resolve_inside(root, value)


def audit(root, ledger='build/feedback-review.json'):
    root = Path(root).resolve()
    errors, decisions, summaries = [], [], Counter()
    counts = Counter({key: 0 for key in sorted(DISPOSITIONS)})

    def fail(message):
        errors.append(message)

    def evidence(row, label):
        if not isinstance(row, dict):
            fail(label + ': evidence must be an object')
            return
        try:
            path = inside(root, row.get('path'))
            if not path.is_file() or check_gates.file_hash(path) != row.get('sha256'):
                fail(label + ': evidence missing or changed')
        except (OSError, ValueError) as exc:
            fail(label + ': ' + str(exc))

    try:
        data = check_gates.read_json(inside(root, ledger))
        snapshot = check_gates.source_snapshot(root)
        current = snapshot['source_fingerprint']
    except (OSError, ValueError) as exc:
        return {'coverage_status': 'blocked', 'errors': [str(exc)], 'release_approved': False}
    if data.get('schema_version') != 1:
        fail('Unsupported ledger schema_version')
    if data.get('source_fingerprint') != current:
        fail('Feedback review is stale for current source')
    reviewer = data.get('reviewer')
    if not isinstance(reviewer, dict) or reviewer.get('mode') not in {'independent', 'self_review'} or not text(reviewer.get('task_id')):
        fail('Actual reviewer mode and task_id are required')
    pages = data.get('pages')
    if not isinstance(pages, dict) or not pages:
        fail('A nonempty explicit page inventory is required')
        pages = {}
    for page_id, value in pages.items():
        try:
            path = inside(root, value)
            if not page_id or path.suffix.lower() not in {'.html', '.htm'} or not path.is_file():
                fail('Missing HTML page: ' + str(page_id))
            elif path.relative_to(root).as_posix() not in snapshot['files'] or path.relative_to(root).parts[0] in check_gates.FINGERPRINT_EXEMPT_DIRS:
                fail('Reviewed HTML page must be bound to the source fingerprint: ' + str(page_id))
        except (OSError, ValueError) as exc:
            fail('Page ' + str(page_id) + ': ' + str(exc))
    checkpoints = data.get('checkpoints')
    if not isinstance(checkpoints, list) or not checkpoints:
        fail('A nonempty checkpoint list is required')
        checkpoints = []
    seen = set()
    for item in checkpoints:
        if not isinstance(item, dict):
            fail('Checkpoint must be an object')
            continue
        identity = item.get('id')
        if not isinstance(identity, str) or not identity or identity in seen:
            fail('Checkpoint IDs must be nonempty and unique')
            continue
        seen.add(identity)
        if not text(item.get('request')) or not isinstance(item.get('required'), bool):
            fail(identity + ': request and boolean required are needed')
        evidence(item.get('source'), identity + ' source')
        applies = item.get('applies_to')
        if not isinstance(applies, list) or not applies or any(not isinstance(p, str) for p in applies):
            fail(identity + ': nonempty applies_to page IDs required')
            continue
        if len(applies) != len(set(applies)) or not set(applies).issubset(pages):
            fail(identity + ': duplicate or unknown applicable page')
        resolutions = item.get('resolutions')
        if not isinstance(resolutions, dict) or set(resolutions) != set(applies):
            fail(identity + ': exactly one resolution for each applicable page required')
            resolutions = resolutions if isinstance(resolutions, dict) else {}
        states = []
        for page in applies:
            row = resolutions.get(page)
            label = identity + '/' + page
            if not isinstance(row, dict):
                fail(label + ': resolution must be an object, not a missing/null value')
                continue
            state = row.get('status')
            if not isinstance(state, str) or state not in DISPOSITIONS:
                fail(label + ': unsupported disposition')
                continue
            if not text(row.get('reason')):
                fail(label + ': specific reason required')
            if state in CLOSED:
                records = row.get('evidence')
                if not isinstance(records, list) or not records or not text(row.get('observation')):
                    fail(label + ': observed, hash-bound evidence required for a closed decision')
                else:
                    for record in records:
                        evidence(record, label)
            if state == 'input_dependent' and (not text(row.get('missing_input')) or not text(row.get('next_action'))):
                fail(label + ': missing_input and next_action required')
            if state == 'superseded' and not text(row.get('superseded_by')):
                fail(label + ': newer decision reference required')
            if state == 'optional' and item.get('required'):
                fail(label + ': required feedback cannot be silently relabeled optional')
            counts[state] += 1
            states.append(state)
            decisions.append({'checkpoint': identity, 'page': page, 'status': state, 'required': item.get('required')})
        summaries[states[0] if states and len(set(states)) == 1 and len(states) == len(applies) else 'mixed_or_unresolved'] += 1
    unresolved = [r for r in decisions if r['required'] and r['status'] in {'open', 'input_dependent'}]
    return {'schema_version': 1, 'checked_at': datetime.now(timezone.utc).isoformat(),
            'coverage_status': 'blocked' if errors else 'pass',
            'required_resolution_status': 'open' if unresolved or errors else 'resolved',
            'source_fingerprint': current, 'page_total': len(pages),
            'checkpoint_total': len(checkpoints), 'page_decision_total': len(decisions),
            'by_disposition': dict(counts), 'checkpoint_summary': dict(summaries),
            'required_open_items': unresolved, 'errors': errors, 'release_approved': False,
            'limits': 'Checks declared coverage, counts and byte freshness only. Does not judge applicability, truth, pixels, reviewer independence, conversion performance or release readiness.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project', type=Path)
    parser.add_argument('--ledger', default='build/feedback-review.json')
    parser.add_argument('--out', help='Optional build/feedback-audit.json or build/*-feedback-audit.json')
    parser.add_argument('--require-resolved', action='store_true', help='Also fail while required items remain open')
    args = parser.parse_args()
    root = args.project.resolve()
    result = audit(root, args.ledger)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.out:
        try:
            dest = inside(root, args.out)
            if not dest.is_relative_to(root / 'build') or not (dest.name == 'feedback-audit.json' or dest.name.endswith('-feedback-audit.json')) or dest == inside(root, args.ledger):
                raise ValueError('Output must be a separate build/*feedback-audit.json report')
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rendered, encoding='utf-8')
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    sys.stdout.write(rendered)
    return int(result['coverage_status'] != 'pass' or (args.require_resolved and result.get('required_resolution_status') != 'resolved'))


if __name__ == '__main__':
    raise SystemExit(main())
