import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import validate
import build_catalog

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.content = Path(self.tmp.name) / 'content'; shutil.copytree(validate.CONTENT, self.content)
        self.output = Path(self.tmp.name) / 'docs/api/v1'
        self.patches = [patch.object(validate, 'CONTENT', self.content), patch.object(build_catalog, 'CONTENT', self.content), patch.object(build_catalog, 'OUTPUT', self.output)]
        for p in self.patches: p.start(); self.addCleanup(p.stop)

    def edit(self, name, fn):
        p = self.content / name; data = validate.read(p); fn(data); build_catalog.write(p, data)

    def test_build_and_validate(self):
        build_catalog.build()
        self.assertEqual(validate.validate_output(self.output), len(list((self.content/'libraries').glob('*.json'))))
        self.assertTrue((self.output/'libraries/room.json').exists())

    def test_deterministic_data_hash(self):
        build_catalog.build(); a = validate.read(self.output/'manifest.json')['dataVersion']
        build_catalog.build(); self.assertEqual(a, validate.read(self.output/'manifest.json')['dataVersion'])

    def test_changed_details_change_revision(self):
        build_catalog.build(); a = validate.read(self.output/'libraries/ktor.json')['revision']
        self.edit('libraries/ktor.json', lambda d: d['overview']['description'].update(en='Changed description'))
        build_catalog.build(); self.assertNotEqual(a, validate.read(self.output/'libraries/ktor.json')['revision'])

    def test_stars_do_not_invalidate_details(self):
        build_catalog.build(); old = validate.read(self.output/'libraries/ktor.json')['revision']; version = validate.read(self.output/'manifest.json')['dataVersion']
        self.edit('libraries/ktor.json', lambda d: d.update(stars=(d['stars'] or 0)+1))
        build_catalog.build(); self.assertEqual(old, validate.read(self.output/'libraries/ktor.json')['revision']); self.assertNotEqual(version, validate.read(self.output/'manifest.json')['dataVersion'])

    def test_unknown_category(self):
        self.edit('libraries/ktor.json', lambda d: d.update(categoryIds=['missing']))
        with self.assertRaisesRegex(ValueError, 'unknown category'): validate.validate_content()

    def test_invalid_artifact_version(self):
        self.edit('libraries/ktor.json', lambda d: d['installation']['artifacts'][1].update(availableVersions=['99.9.9']))
        with self.assertRaisesRegex(ValueError, 'unknown artifact version'): validate.validate_content()

    def test_dangling_discover_reference(self):
        self.edit('discover.json', lambda d: d['sections'][0]['libraryIds'].append('missing'))
        with self.assertRaisesRegex(ValueError, 'unknown library'): validate.validate_content()

    def test_mixed_versions_rejected(self):
        build_catalog.build(); p = self.output/'discover.json'; d = validate.read(p); d['dataVersion']='0'*64; build_catalog.write(p,d)
        with self.assertRaisesRegex(ValueError,'Mixed data versions'): validate.validate_output(self.output)

    def test_asset_change_invalidates_catalog(self):
        build_catalog.build(); version = validate.read(self.output/'manifest.json')['dataVersion']
        with (self.content/'assets/logos/ktor.png').open('ab') as f: f.write(b'changed')
        build_catalog.build(); self.assertNotEqual(version, validate.read(self.output/'manifest.json')['dataVersion'])

    def test_missing_logo_is_null(self):
        (self.content/'assets/logos/ktor.png').unlink()
        self.edit('libraries/kamel.json', lambda d: d.pop('iconUrl', None))
        build_catalog.build()
        cards = {d['id']: d for d in validate.read(self.output/'catalog.json')['libraries']}
        self.assertIsNone(cards['ktor']['iconUrl'])
        self.assertIsNone(cards['kamel']['iconUrl'])

    def test_logo_auto_discovery(self):
        self.edit('libraries/coil.json', lambda d: d.pop('iconUrl', None))
        build_catalog.build()
        card = next(d for d in validate.read(self.output/'catalog.json')['libraries'] if d['id'] == 'coil')
        self.assertIsNotNone(card['iconUrl'])
        self.assertTrue((self.output / card['iconUrl']).is_file())

    def test_missing_preview_still_rejected(self):
        (self.content/'assets/previews/coil.png').unlink()
        with self.assertRaisesRegex(ValueError, 'missing asset'): validate.validate_content()

    def test_app_release_independent_of_catalog(self):
        build_catalog.build()
        before = validate.read(self.output/'manifest.json')
        release = {'appVersion': '2.0.0', 'appVersionCode': 20, 'appUpdateUrl': 'https://example.com/releases'}
        build_catalog.write(self.content/'app.json', release)
        build_catalog.build()
        after = validate.read(self.output/'manifest.json')
        self.assertEqual(before['dataVersion'], after['dataVersion'])
        for key, value in release.items():
            self.assertEqual(after[key], value)

    def test_partial_app_release_rejected(self):
        self.edit('app.json', lambda d: d.update(appVersion='2.0.0', appVersionCode=None, appUpdateUrl=None))
        with self.assertRaises(ValueError): validate.validate_content()

    def test_metadata_failure_is_nonfatal(self):
        import update_metadata
        before = validate.read(self.content/'libraries/ktor.json')
        with patch.object(update_metadata, 'CONTENT', self.content), patch.object(update_metadata, 'get', side_effect=TimeoutError):
            report = update_metadata.refresh()
        self.assertTrue(any(x.get('status') == 'fetch_failed' for x in report))
        self.assertEqual(before, validate.read(self.content/'libraries/ktor.json'))
        build_catalog.build()

if __name__ == '__main__': unittest.main()
