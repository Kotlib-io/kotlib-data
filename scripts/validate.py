"""Validate schemas, references and generated API. Run from any directory."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
OUTPUT = ROOT / 'docs/api/v1'
DETAIL_KEYS = ('overview', 'links', 'installation', 'versions', 'examples', 'previews', 'alternatives')

def read(path):
    with path.open(encoding='utf-8') as f:
        return json.load(f)

def check(condition, message):
    if not condition:
        raise ValueError(message)

def schema(name, data):
    validator = Draft202012Validator(read(ROOT / 'schemas' / f'{name}.schema.json'), format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: str(list(e.absolute_path)))
    if errors:
        raise ValueError(f'{name}: ' + '\n'.join(f'{list(e.absolute_path)}: {e.message}' for e in errors[:5]))

def unique(items, key, label):
    values = [x[key] for x in items]
    check(len(set(values)) == len(values), f'Duplicate {label}: {values}')
    return set(values)

def read_app_release():
    release = read(CONTENT / 'app.json')
    schema('app', release)
    return release


def validate_content():
    read_app_release()
    categories = read(CONTENT / 'categories.json'); schema('categories', categories)
    category_ids = unique(categories, 'id', 'category IDs')
    libs = []
    for path in sorted((CONTENT / 'libraries').glob('*.json')):
        try:
            d = read(path); schema('library', d)
        except (ValueError, OSError) as exc:
            raise ValueError(f'{path}: {exc}') from exc
        check(path.stem == d['id'], f'{path}: filename must match ID')
        libs.append(d)
    check(bool(libs), 'No libraries')
    lib_ids = unique(libs, 'id', 'library IDs')
    for d in libs:
        id = d['id']; ins = d['installation']; artifacts = ins['artifacts']
        check(set(d['categoryIds']) <= category_ids, f'{id}: unknown category')
        artifact_ids = unique(artifacts, 'id', f'{id} artifact IDs')
        unique(artifacts, 'alias', f'{id} artifact aliases')
        unique(ins['plugins'], 'id', f'{id} plugin IDs')
        versions = unique(d['versions'], 'version', f'{id} versions')
        stable = {v['version'] for v in d['versions'] if v['channel'] == 'stable'}
        check(d['latestStableVersion'] is None or d['latestStableVersion'] in stable, f'{id}: invalid stable version')
        check(ins['defaultArtifactId'] in artifact_ids, f'{id}: missing default artifact')
        default = next(a for a in artifacts if a['id'] == ins['defaultArtifactId'])
        check(ins['defaultSourceSet'] in default['sourceSets'], f'{id}: invalid default source set')
        if d['latestStableVersion'] is not None:
            check(d['latestStableVersion'] in default['availableVersions'], f'{id}: default artifact lacks stable version')
        for a in artifacts:
            check(set(a['platforms']) <= set(d['platforms']), f'{id}: artifact platform mismatch')
            check(set(a['availableVersions']) <= versions, f'{id}: unknown artifact version')
            check(a['repository'] in ins['repositories'], f'{id}: repository missing')
        unique(d['examples'], 'id', f'{id} example IDs'); unique(d['previews'], 'id', f'{id} preview IDs')
        for ex in d['examples']:
            check(ex['targetVersion'] in versions and (ex['testedVersion'] is None or ex['testedVersion'] in versions), f'{id}: invalid example version')
            check(set(ex['requiredArtifactIds']) <= artifact_ids, f'{id}: unknown example artifact')
            for a in artifacts:
                if a['id'] in ex['requiredArtifactIds']:
                    check(ex['targetVersion'] in a['availableVersions'], f'{id}: example artifact version missing')
        for alt in d['alternatives']:
            check('libraryId' not in alt or (alt['libraryId'] in lib_ids and alt['libraryId'] != id), f'{id}: invalid alternative')
        paths = [p['url'] for p in d['previews'] if p['type'] == 'image']
        for path in paths:
            check((CONTENT / path).is_file(), f'{id}: missing asset {path}')
    discover = read(CONTENT / 'discover.json'); schema('discover', discover)
    unique(discover['sections'], 'id', 'section IDs')
    collection_ids = unique(discover['collections'], 'id', 'collection IDs')
    for entry in discover['sections'] + discover['collections']:
        check(set(entry.get('libraryIds', [])) <= lib_ids, f'{entry["id"]}: unknown library')
        if 'action' in entry:
            a = entry['action']; targets = collection_ids if a['type'] == 'open_collection' else lib_ids
            check(a['targetId'] in targets, f'{entry["id"]}: invalid action')
    return categories, libs, discover

def validate_output(root=OUTPUT):
    from build_catalog import digest
    import hashlib
    m = read(root / 'manifest.json'); c = read(root / 'catalog.json'); d = read(root / 'discover.json')
    schema('manifest', m); schema('catalog', c); schema('discover-output', d)
    check(m['dataVersion'] == c['dataVersion'] == d['dataVersion'], 'Mixed data versions')
    check(m['libraryCount'] == len(c['libraries']), 'Wrong library count')
    check(digest({'catalog': {k:v for k,v in c.items() if k != 'dataVersion'}, 'discover': {k:v for k,v in d.items() if k != 'dataVersion'}}) == m['dataVersion'], 'Data hash mismatch')
    for item in c['libraries']:
        details = read(root / item['detailPath']); schema('detail', details)
        check(details['id'] == item['id'], 'Wrong detail ID')
        check(details['revision'] == item['detailRevision'] == digest({k:v for k,v in details.items() if k != 'revision'}), 'Detail revision mismatch')
        paths = ([item['iconUrl']] if item['iconUrl'] else []) + [p['url'] for p in details['previews'] if p['type']=='image']
        for p in paths:
            asset = root / p
            check(asset.is_file(), f'Missing published asset {p}')
            check(asset.stem.endswith('-' + hashlib.sha256(asset.read_bytes()).hexdigest()), f'Asset hash mismatch: {p}')
    return len(c['libraries'])

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', action='store_true'); args = parser.parse_args()
    _, libs, _ = validate_content()
    print(f'Validated {len(libs)} source libraries')
    if args.output: print(f'Validated {validate_output()} published libraries')
