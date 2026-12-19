"""Validate public media; report only explicitly recorded local imports as optional."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--require-local', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'assets/manifest.json').read_text())
    if manifest.get('format') != 'caseys-assets-v1':
        raise ValueError('Unknown asset manifest format')
    local = {r['path']: r['sha256'] for r in json.loads((ROOT / 'docs/local-media.json').read_text())['assets']}
    errors, absent, verified = [], [], 0
    for record in manifest['assets']:
        name = record['path']
        relative = PurePosixPath(name)
        if relative.is_absolute() or '..' in relative.parts or not name.startswith('assets/') or '\\' in name:
            errors.append('Invalid asset path: ' + name)
            continue
        path = ROOT / name
        if not path.is_file():
            if local.get(name) == record['sha256'] and not args.require_local:
                absent.append(name)
            else:
                errors.append('Missing asset: ' + name)
            continue
        with path.open('rb') as source:
            digest = hashlib.file_digest(source, 'sha256').hexdigest()
        if digest != record['sha256']:
            errors.append('Checksum mismatch: ' + name)
        else:
            verified += 1
    html = ROOT / 'Caseys-Room-with-Mood-Ring.html'
    if html.stat().st_size >= 4 * 1024 * 1024:
        errors.append('Main HTML must remain below 4 MiB')
    if manifest.get('htmlSha256'):
        with html.open('rb') as source:
            digest = hashlib.file_digest(source, 'sha256').hexdigest()
        if digest != manifest['htmlSha256']:
            errors.append('Main HTML checksum differs from the asset manifest')
    if errors:
        print('\n'.join(errors[:30]), file=sys.stderr)
        return 1
    print(f'Verified {verified:,} asset records and main HTML.')
    if absent:
        print(f'{len(absent)} recorded local-only artwork/font files are not present in this public checkout.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
