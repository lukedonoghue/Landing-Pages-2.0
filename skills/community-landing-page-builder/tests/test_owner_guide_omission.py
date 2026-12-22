"""Static omission checks reuse the actual source contract, without a fake URL."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
VALIDATOR = SKILL / 'scripts/validate_page.py'
HTML = '''<!doctype html><html lang="en"><head>
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Service</title>
</head><body><a class="skip-link" href="#main">Skip to content</a>
<main id="main"><h1>Discuss the service with our team</h1>
<a data-primary-action href="tel:+15555550123">Call the team</a></main>
<footer><a href="privacy.html">Privacy</a></footer></body></html>'''


class OwnerGuideOmissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'public').mkdir()
        (self.root / 'research').mkdir()
        (self.root / 'build').mkdir()
        (self.root / 'public/index.html').write_text(HTML)
        (self.root / 'public/privacy.html').write_text('<main><h1>Privacy</h1></main>')
        self.source = self.root / 'research/owner-scope.txt'
        self.source.write_text('Owner instruction: Build the service pages only. Do not create a PDF guide or lead magnet for this review.')
        self.catalogue = {
            'enabled': False,
            'omission_reason': 'The owner excluded the PDF from this call-led review scope; no guide is advertised or promised.',
            'omission_evidence': [{
                'path': 'research/owner-scope.txt',
                'sha256': hashlib.sha256(self.source.read_bytes()).hexdigest(),
                'excerpt': self.source.read_text(),
            }],
        }

    def save(self, catalogue):
        (self.root / 'funnel.json').write_text(json.dumps({
            'backend': {'provider': 'none'}, 'quality': {'reader_guide_version': 1},
            'catalogue': catalogue,
        }))

    def run_validator(self, *extra):
        result = subprocess.run([sys.executable, str(VALIDATOR), str(self.root),
                                 '--source-site', 'https://business.example.test', *extra],
                                capture_output=True, text=True)
        return result, json.loads(result.stdout)

    def test_owner_exclusion_uses_retained_instruction_without_a_web_url(self):
        self.save(self.catalogue)
        result, report = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(report['checks']['brochure_omission_reason'], self.catalogue['omission_reason'])
        self.assertEqual(report['checks']['brochure_omission_evidence']['validated_source_evidence'], self.catalogue['omission_evidence'])
        self.assertFalse((self.root / 'build/strategy-brief.md').exists())

    def test_missing_changed_or_unanchored_owner_evidence_blocks(self):
        for mutation in ['missing_evidence', 'missing_file', 'changed_hash', 'unanchored_excerpt']:
            with self.subTest(mutation=mutation):
                catalogue = json.loads(json.dumps(self.catalogue))
                if mutation == 'missing_evidence':
                    catalogue.pop('omission_evidence')
                elif mutation == 'missing_file':
                    catalogue['omission_evidence'][0]['path'] = 'research/absent.txt'
                elif mutation == 'changed_hash':
                    catalogue['omission_evidence'][0]['sha256'] = '0' * 64
                else:
                    catalogue['omission_evidence'][0]['excerpt'] = 'A different sentence that is not in the actual owner instruction.'
                self.save(catalogue)
                result, report = self.run_validator()
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(any('PDF omission:' in failure for failure in report['failures']))

    def test_no_selected_exclusion_still_requires_the_guide(self):
        self.save({'enabled': True})
        result, report = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(any('No linked local PDF' in failure for failure in report['failures']))

    def test_omission_does_not_waive_a_dead_promised_download(self):
        self.save(self.catalogue)
        path = self.root / 'public/index.html'
        path.write_text(HTML.replace('</main>', '<a href="/assets/promised-guide.pdf">Download the guide</a></main>'))
        result, report = self.run_validator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('index.html: /assets/promised-guide.pdf', report['checks']['missing_local_assets'])

    def test_legacy_cli_omission_remains_compatible(self):
        reason = 'Buyer research supports a direct conversation instead of a separate downloadable guide.'
        (self.root / 'build/strategy-brief.md').write_text(reason + '\nSource: https://business.example.test/service\n')
        result, report = self.run_validator('--omit-brochure-reason', reason)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(report['checks']['brochure_omission_evidence']['source_url_recorded'])

    def test_legacy_cli_cannot_override_invalid_configured_evidence(self):
        catalogue = dict(self.catalogue)
        catalogue['omission_evidence'] = []
        self.save(catalogue)
        reason = self.catalogue['omission_reason']
        (self.root / 'build/strategy-brief.md').write_text(reason + '\nhttps://business.example.test/service\n')
        result, report = self.run_validator('--omit-brochure-reason', reason)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(any('PDF omission:' in failure for failure in report['failures']))


if __name__ == '__main__':
    unittest.main()
