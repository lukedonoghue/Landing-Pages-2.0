"""Synthetic coverage/freshness tests. These do not establish actual page quality."""
from pathlib import Path
import copy
import json
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import check_gates
import feedback_audit


class FeedbackAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name, text in {'public/a/index.html': '<h1>Offer A</h1>', 'public/b/index.html': '<h1>Offer B</h1>',
                           'public/styles.css': 'h1{color:black}', 'research/request.txt': 'Fix both headings',
                           'build/observations.json': '{"synthetic":true}'}.items():
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        self.evidence = lambda name: {'path': name, 'sha256': check_gates.file_hash(self.root / name)}
        row = {'status': 'fixed', 'reason': 'Synthetic correction', 'observation': 'Synthetic observed behavior',
               'evidence': [self.evidence('build/observations.json')]}
        self.data = {'schema_version': 1, 'source_fingerprint': check_gates.source_snapshot(self.root)['source_fingerprint'],
                     'reviewer': {'mode': 'self_review', 'task_id': 'synthetic-review'},
                     'pages': {'a': 'public/a/index.html', 'b': 'public/b/index.html'},
                     'checkpoints': [{'id': 'C1', 'request': 'Fix headings', 'required': True,
                                      'source': self.evidence('research/request.txt'), 'applies_to': ['a', 'b'],
                                      'resolutions': {'a': copy.deepcopy(row), 'b': copy.deepcopy(row)}}]}

    def run_audit(self):
        (self.root / 'build/feedback-review.json').write_text(json.dumps(self.data))
        return feedback_audit.audit(self.root)

    def test_counts_do_not_mix_checkpoints_with_page_decisions(self):
        d = self.run_audit()
        self.assertEqual(d['coverage_status'], 'pass')
        self.assertEqual((d['checkpoint_total'], d['page_decision_total']), (1, 2))
        self.assertEqual(sum(d['by_disposition'].values()), 2)
        self.assertEqual(sum(d['checkpoint_summary'].values()), 1)
        self.assertFalse(d['release_approved'])

    def test_a_shared_fix_cannot_omit_one_applicable_page(self):
        del self.data['checkpoints'][0]['resolutions']['b']
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_null_or_scalar_resolution_cannot_claim_required_work_is_resolved(self):
        for value in [None, '', 'fixed', [], 1]:
            with self.subTest(value=value):
                self.data['checkpoints'][0]['resolutions']['b'] = value
                result = self.run_audit()
                self.assertEqual(result['coverage_status'], 'blocked')
                self.assertEqual(result['required_resolution_status'], 'open')

    def test_review_pages_cannot_escape_source_freshness_in_build_or_docs(self):
        for directory in ['build', 'docs']:
            with self.subTest(directory=directory):
                path = self.root / directory / 'review-page.html'
                path.parent.mkdir(exist_ok=True)
                path.write_text('<h1>Unbound review page</h1>')
                self.data['pages']['b'] = directory + '/review-page.html'
                self.data['source_fingerprint'] = check_gates.source_snapshot(self.root)['source_fingerprint']
                self.assertEqual(self.run_audit()['coverage_status'], 'blocked')
                path.write_text('<h1>Changed after review</h1>')
                self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_duplicate_checkpoint_is_not_counted_as_two_fixes(self):
        self.data['checkpoints'].append(copy.deepcopy(self.data['checkpoints'][0]))
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_unrecognized_and_duplicate_page_ids_are_rejected(self):
        self.data['checkpoints'][0]['applies_to'] = ['a', 'a', 'missing']
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_changed_source_invalidates_previous_review(self):
        (self.root / 'public/styles.css').write_text('h1{font-size:2px}')
        self.assertIn('stale', ' '.join(self.run_audit()['errors']))

    def test_changed_capture_evidence_invalidates_closure(self):
        (self.root / 'build/observations.json').write_text('{"changed":true}')
        self.assertIn('evidence missing or changed', ' '.join(self.run_audit()['errors']))

    def test_input_dependent_is_covered_but_not_resolved(self):
        self.data['checkpoints'][0]['resolutions']['b'] = {'status': 'input_dependent', 'reason': 'Asset pending',
            'missing_input': 'Authorized video', 'next_action': 'Owner supplies video'}
        d = self.run_audit()
        self.assertEqual(d['coverage_status'], 'pass')
        self.assertEqual(d['required_resolution_status'], 'open')
        self.assertEqual(d['checkpoint_summary'], {'mixed_or_unresolved': 1})
        result = subprocess.run([sys.executable, str(SCRIPTS / 'feedback_audit.py'), str(self.root), '--require-resolved'], capture_output=True)
        self.assertEqual(result.returncode, 1)

    def test_deferred_item_needs_an_owner_action(self):
        self.data['checkpoints'][0]['resolutions']['b'] = {'status': 'input_dependent', 'reason': 'Waiting'}
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_withdrawn_finding_needs_actual_evidence(self):
        self.data['checkpoints'][0]['resolutions']['a'] = {'status': 'withdrawn', 'reason': 'Not a defect'}
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_truthy_nontext_cannot_replace_a_real_observation(self):
        for key in ['reason', 'observation']:
            with self.subTest(field=key):
                row = self.data['checkpoints'][0]['resolutions']['a']
                original = row[key]
                row[key] = {'pass': True}
                self.assertEqual(self.run_audit()['coverage_status'], 'blocked')
                row[key] = original

    def test_cannot_relabel_required_work_as_optional(self):
        self.data['checkpoints'][0]['resolutions']['a']['status'] = 'optional'
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_secret_traversal_and_symlinks_are_not_evidence(self):
        for value in ['../outside.json', '/tmp/outside.json', '.secrets/data.json']:
            with self.subTest(path=value):
                self.data['checkpoints'][0]['source']['path'] = value
                self.assertEqual(self.run_audit()['coverage_status'], 'blocked')
        self.data['checkpoints'][0]['source'] = self.evidence('research/request.txt')
        (self.root / 'build/link.json').symlink_to(self.root / 'build/observations.json')
        self.data['checkpoints'][0]['resolutions']['a']['evidence'][0]['path'] = 'build/link.json'
        self.assertEqual(self.run_audit()['coverage_status'], 'blocked')

    def test_output_cannot_overwrite_the_copy_master(self):
        self.run_audit()
        master = self.root / 'build/page-copy.json'
        master.write_text('{"keep":"copy"}')
        result = subprocess.run([sys.executable, str(SCRIPTS / 'feedback_audit.py'), str(self.root), '--out', 'build/page-copy.json'], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(master.read_text(), '{"keep":"copy"}')


if __name__ == '__main__':
    unittest.main()
