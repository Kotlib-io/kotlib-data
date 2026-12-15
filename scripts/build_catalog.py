"""Generate public API from validated sources. No network access required."""
import hashlib
import json
import shutil
import tempfile
from copy import deepcopy
from pathlib import Path
from datetime import datetime, timezone
from validate import CONTENT, OUTPUT, DETAIL_KEYS, validate_content, validate_output, read_app_release

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def build():
    cats, libs, discover = validate_content()
    app_release = read_app_release()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        stage = Path(tmp) / 'v1'; stage.mkdir()
        cards = []
        def publish_asset(relative):
            source = CONTENT / relative
            original = Path(relative)
            asset_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            output = original.with_name(f'{original.stem}-{asset_hash}{original.suffix}')
            target = stage / output; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            return output.as_posix()
        for original in libs:
            lib = deepcopy(original)
            candidates = [lib.get('iconUrl')] + [
                f'assets/logos/{lib["id"]}.{ext}' for ext in ('png', 'webp', 'jpg', 'gif')
            ]
            icon = next((p for p in candidates if p and (CONTENT / p).is_file()), None)
            lib['iconUrl'] = publish_asset(icon) if icon else None
            for preview in lib['previews']:
                if preview['type'] == 'image': preview['url'] = publish_asset(preview['url'])
            detail = {'schemaVersion': 1, **{k:lib[k] for k in ('id', 'name', 'publisher', *DETAIL_KEYS)}}
            revision = digest(detail); detail['revision'] = revision
            path = f'libraries/{lib["id"]}.json'; write(stage / path, detail)
            card = {k:v for k,v in lib.items() if k not in (*DETAIL_KEYS, 'metadataRepository')}
            card.update(detailRevision=revision, detailPath=path); cards.append(card)
        catalog = {'schemaVersion': 1, 'categories': sorted(cats, key=lambda x:(x['order'],x['id'])), 'libraries': cards}
        discover = {'schemaVersion': 1, **discover}
        data_version = digest({'catalog':catalog,'discover':discover})
        write(stage / 'catalog.json', {**catalog,'dataVersion':data_version})
        write(stage / 'discover.json', {**discover,'dataVersion':data_version})
        write(stage / 'manifest.json', {'schemaVersion':1,'dataVersion':data_version,'updatedAt':datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),'libraryCount':len(cards),'files':{'catalog':'catalog.json','discover':'discover.json'},'supportedLanguages':['en','fa'],'defaultLanguage':'en', **app_release})
        validate_output(stage)
        # Only replace generated output after the complete staging directory passes checks.
        if OUTPUT.exists(): shutil.rmtree(OUTPUT)
        stage.rename(OUTPUT)
    print(f'Built {len(cards)} libraries; dataVersion={data_version[:12]}')

if __name__ == '__main__': build()
