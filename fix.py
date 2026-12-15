#!/usr/bin/env python3
"""Run from the root of kotlib-data. No commits or pushes are performed."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()

def load(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8'))

def dump(p, value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'

changes = {}
def edit(p, fn):
    changes[p] = fn((ROOT / p).read_text(encoding='utf-8'))

def replace(s, old, new):
    if old not in s:
        if new in s: return s
        raise RuntimeError(f'Unexpected file contents: {old[:120]}')
    return s.replace(old, new, 1)


def optional_replace(s, old, new):
    """Documentation wording may vary between repository revisions."""
    return s.replace(old, new, 1) if old in s else s


def main():
    changes.clear()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app-version')
    parser.add_argument('--app-version-code', type=int)
    parser.add_argument('--app-update-url')
    parser.add_argument('--no-test', action='store_true')
    args = parser.parse_args()
    if not (ROOT / 'scripts/validate.py').is_file():
        parser.error('Run from the kotlib-data repository root')
    values = (args.app_version, args.app_version_code, args.app_update_url)
    if any(v is not None for v in values) and not all(v is not None for v in values):
        parser.error('Supply all three app release options together')
    import re
    if args.app_version is not None and (not re.fullmatch(r'[0-9][0-9A-Za-z.+_-]{0,99}', args.app_version) or args.app_version_code < 1 or not re.fullmatch(r'https://[^\s]+', args.app_update_url)):
        parser.error('Invalid release version, version code or HTTPS update URL')
    for path in sorted((ROOT/'content/libraries').glob('*.json')):
        p = str(path.relative_to(ROOT)); d = load(p)
        if not d.get('iconUrl') or not (ROOT/'content'/d['iconUrl']).is_file(): d['iconUrl'] = None
        d['categoryIds'] = [{'image-loading':'images','database':'storage'}.get(c,c) for c in d['categoryIds']]
        if d['id'] in ('compose-navigation','datastore'): d['metadataRepository'] = None
        if d != load(p): changes[p] = dump(p,d)
    p='content/categories.json'; cats=load(p)
    for id,en,fa,icon in [('concurrency','Concurrency','هم‌زمانی','workflow'),('serialization','Serialization','سریال‌سازی','braces'),('logging','Logging','ثبت لاگ','terminal')]:
        if not any(c['id']==id for c in cats): cats.append(dict(id=id,name=dict(en=en,fa=fa),icon=icon,order=max(c['order'] for c in cats)+1))
    changes[p]=dump(p,cats)
    for name in ('library','detail'):
        p=f'schemas/{name}.schema.json'; d=load(p)
        d['properties']['installation']['properties']['artifacts']['items']['properties']['sourceSets']['items']['pattern']=r'^[a-z][A-Za-z0-9]*(Main|Test)$'
        if name=='library': d['required']=[k for k in d['required'] if k!='iconUrl']
        changes[p]=dump(p,d)
    props={'appVersion':{'type':['string','null'],'minLength':1,'maxLength':100,'pattern':r'^[0-9][0-9A-Za-z.+_-]*$'},'appVersionCode':{'type':['integer','null'],'minimum':1},'appUpdateUrl':{'type':['string','null'],'pattern':r'^https://[^\s]+$'}}
    keys=list(props)
    one_of=[{'properties':{k:{'type':'null'} for k in keys}},{'properties':{'appVersion':{'type':'string'},'appVersionCode':{'type':'integer'},'appUpdateUrl':{'type':'string'}}}]
    p='content/app.json'
    if any(v is not None for v in values) or not (ROOT/p).exists(): changes[p]=dump(p,dict(zip(keys,values)))
    p='schemas/app.schema.json'; changes[p]=dump(p,{'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','properties':props,'required':keys,'oneOf':one_of,'additionalProperties':False})
    p='schemas/manifest.schema.json'; d=load(p); d['properties'].update(props); d['required']=list(dict.fromkeys(d['required']+keys)); d['oneOf']=one_of; changes[p]=dump(p,d)
    def validator(s):
        if 'def read_app_release():' not in s:
            s=replace(s,'def validate_content():\n',"def read_app_release():\n    release = read(CONTENT / 'app.json')\n    schema('app', release)\n    return release\n\n\ndef validate_content():\n    read_app_release()\n")
        s=replace(s,"        d = read(path); schema('library', d)","        try:\n            d = read(path); schema('library', d)\n        except (ValueError, OSError) as exc:\n            raise ValueError(f'{path}: {exc}') from exc") if '        try:\n            d = read(path); schema' not in s else s
        return replace(s,"        paths = ([d['iconUrl']] if d['iconUrl'] else []) + [p['url'] for p in d['previews'] if p['type'] == 'image']","        paths = [p['url'] for p in d['previews'] if p['type'] == 'image']")
    edit('scripts/validate.py',validator)
    def builder(s):
        if 'validate_output, read_app_release' not in s: s=replace(s,'validate_content, validate_output','validate_content, validate_output, read_app_release')
        if '    app_release = read_app_release()' not in s: s=replace(s,'    cats, libs, discover = validate_content()','    cats, libs, discover = validate_content()\n    app_release = read_app_release()')
        s=replace(s,"            if lib['iconUrl']: lib['iconUrl'] = publish_asset(lib['iconUrl'])",'''            candidates = [lib.get('iconUrl')] + [
                f'assets/logos/{lib["id"]}.{ext}' for ext in ('png', 'webp', 'jpg', 'gif')
            ]
            icon = next((p for p in candidates if p and (CONTENT / p).is_file()), None)
            lib['iconUrl'] = publish_asset(icon) if icon else None''')
        return replace(s,"'defaultLanguage':'en'})","'defaultLanguage':'en', **app_release})")
    edit('scripts/build_catalog.py',builder)
    def metadata(s):
        old="""        data = get(f'https://api.github.com/repos/{repo}', token)
        try: release = get(f'https://api.github.com/repos/{repo}/releases/latest', token)
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            release = None
        # All requests must succeed before writing any file; a failed deployment leaves live data intact."""
        new="""        try:
            data = get(f'https://api.github.com/repos/{repo}', token)
            try:
                release = get(f'https://api.github.com/repos/{repo}/releases/latest', token)
            except urllib.error.HTTPError as exc:
                if exc.code != 404:
                    raise
                release = None
            stars = data['stargazers_count']
            if type(stars) is not int or stars < 0:
                raise ValueError('Invalid upstream star count')
            if release is not None:
                if not isinstance(release['tag_name'], str) or not isinstance(release['html_url'], str):
                    raise ValueError('Invalid upstream release metadata')
        except (OSError, ValueError, KeyError, TypeError) as exc:
            report.append({'libraryId': lib['id'], 'repository': repo,
                           'status': 'fetch_failed', 'error': type(exc).__name__})
            print(f'Warning: metadata unavailable for {lib["id"]} ({type(exc).__name__})')
            continue"""
        return replace(s,old,new)
    edit('scripts/update_metadata.py',metadata)
    def tests(s):
        old="""    def test_missing_asset(self):
        (self.content/'assets/logos/ktor.png').unlink()
        with self.assertRaisesRegex(ValueError,'missing asset'): validate.validate_content()"""
        new="""    def test_missing_logo_is_null(self):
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
        build_catalog.build()"""
        return replace(s,old,new)
    edit('tests/test_catalog.py',tests)
    def readme(s):
        s=optional_replace(s,'If upstream requests fail, deployment fails and the previously deployed site remains available. AndroidX\'s monorepo stars are intentionally not used for Room.','Upstream metadata failures are recorded in the review report and do not block valid deployments. Monorepo stars are not used for Room, DataStore or Compose Navigation.')
        s=optional_replace(s,'| GET | `manifest.json` | Schema version and content hash |','| GET | `manifest.json` | App update metadata, schema version and content hash |')
        if '## App update check' not in s: s+='''\n## App update check

Edit `content/app.json` after publishing a real app release. Set `appVersion`, a strictly increasing integer `appVersionCode`, and an HTTPS `appUpdateUrl`. Until configured, all three are null. Fetch the manifest on startup and compare version codes even if `dataVersion` is unchanged. Show an update action only for newer versions. The API does not install updates itself.

Logos are optional. Missing logos are returned as `null`; existing files in `content/assets/logos/<id>.png` (or webp/jpg/gif) are discovered automatically. Image previews still require real files.

'''
        return s
    if (ROOT/'README.md').is_file(): edit('README.md',readme)
    def api(s):
        s=optional_replace(s,'    val defaultLanguage: String\n','    val defaultLanguage: String,\n    val appVersion: String? = null,\n    val appVersionCode: Long? = null,\n    val appUpdateUrl: String? = null\n')
        if 'Compare remote appVersionCode' not in s: s+='\n## App update and optional logos\n\nCompare remote appVersionCode against the installed build code on every startup, independently of dataVersion. A null release disables the update prompt. Open only a trusted HTTPS release URL when a newer build is available. The catalog iconUrl is null if no logo exists.\n'
        return s
    if (ROOT/'API.md').is_file(): edit('API.md',api)
    def guide(s):
        s=optional_replace(s,'اگر upstream خطا بدهد انتشار متوقف می‌شود. آمار Room از مخزن کلی AndroidX محاسبه نمی‌شود.','اگر متادیتا دریافت نشود، خطا در گزارش ثبت می‌شود و انتشار معتبر ادامه می‌یابد. آمار مخازن کلی برای Room، DataStore و Compose Navigation استفاده نمی‌شود.')
        if '## بررسی نسخه برنامه' not in s: s+='\n## بررسی نسخه برنامه\n\nدر content/app.json نسخه واقعی برنامه، عدد صعودی appVersionCode و لینک HTTPS دانلود را ثبت کن. تا زمان تنظیم نسخه هر سه null هستند. برنامه هنگام شروع manifest را دریافت و کد نسخه را مستقل از dataVersion مقایسه می‌کند. لوگو اختیاری است و اگر موجود نباشد iconUrl در خروجی null خواهد بود.\n'
        return s
    if (ROOT/'GUIDE.fa.md').is_file(): edit('GUIDE.fa.md',guide)
    def contributing(s):
        if 'Logos are optional.' not in s: s+='\nLogos are optional. Set `iconUrl` to null or omit it; existing logos named after the library ID are discovered automatically.\n'
        return s
    if (ROOT/'CONTRIBUTING.md').is_file(): edit('CONTRIBUTING.md',contributing)
    # All replacement checks finish before any files are written.
    for p,s in changes.items():
        dest=ROOT/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(s,encoding='utf-8')
    print(f'Prepared {len(changes)} files. No changes were committed or pushed.')
    if not args.no_test:
        for command in [['scripts/validate.py'],['scripts/build_catalog.py'],['scripts/validate.py','--output'],['-m','unittest','discover','-s','tests','-v']]:
            subprocess.run([sys.executable,*command],cwd=ROOT,check=True)
        print('Validation, build and tests passed. Review git diff before committing.')

if __name__=='__main__': main()
