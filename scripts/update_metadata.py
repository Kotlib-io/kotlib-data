"""Refresh GitHub repository stats and report candidate versions, never auto-promote a dependency."""
import argparse
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from validate import CONTENT, validate_content, read
from build_catalog import write


def get(url, token=None):
    headers = {'User-Agent':'kotlib-data/1.0','Accept':'application/vnd.github+json'}
    if token: headers['Authorization'] = f'Bearer {token}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as res:
        return json.load(res)

def refresh():
    _, libs, _ = validate_content(); token = os.environ.get('GITHUB_TOKEN'); changes=[]; report=[]
    now = datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
    for lib in libs:
        repo = lib['metadataRepository']
        if not repo: continue
        try:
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
            continue
        if lib['stars'] != data['stargazers_count'] or lib['metadataUpdatedAt'] is None:
            lib['stars'] = data['stargazers_count']; lib['metadataUpdatedAt'] = now
        if release:
            tag = release['tag_name']; candidate = tag.removeprefix('v')
            report.append({'libraryId':lib['id'],'pinnedVersion':lib['latestStableVersion'],'upstreamTag':tag,'reviewRequired':candidate != lib['latestStableVersion'],'url':release['html_url']})
            if candidate == lib['latestStableVersion'] and release.get('published_at'):
                lib['updatedAt'] = release['published_at']
                for v in lib['versions']:
                    if v['version'] == candidate: v['releasedAt'] = release['published_at']; v['releaseUrl'] = release['html_url']
        changes.append(lib)
    for lib in changes: write(CONTENT / 'libraries' / f'{lib["id"]}.json', lib)
    validate_content()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',default='');a=p.parse_args(); result=refresh()
    if a.report:
        from pathlib import Path
        write(Path(a.report), result)
