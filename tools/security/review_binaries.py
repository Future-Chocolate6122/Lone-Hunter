#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Security review of the Windows binaries shipped with Lone Hunter.

    tools/security/review_binaries.py FILE_OR_DIR... [--json OUT]

For every PE file (.exe, .dll) found: size and SHA-256; the Authenticode signature (osslsigncode
verify: valid or not, and the signer); the imported DLLs and whether any of them is a network
library; the delay-loaded DLLs; and the URLs, host names and IPv4 addresses found in its strings.
Needs `pefile` (pip) and `osslsigncode` (apt) on Linux. Nothing is executed: the files are only read.
Exit status 0 always: the report is for a person to judge (docs/SECURITY_REVIEW.md).
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pefile

# Windows libraries that open network connections or resolve names.
NETWORK_DLLS = {'ws2_32.dll', 'wsock32.dll', 'mswsock.dll', 'wininet.dll', 'winhttp.dll', 'urlmon.dll',
                'dnsapi.dll', 'iphlpapi.dll', 'webio.dll', 'winhttpcom.dll', 'websocket.dll', 'netapi32.dll',
                'rasapi32.dll', 'httpapi.dll', 'fwpuclnt.dll', 'bcryptprimitives.dll_network_placeholder'}
URL = re.compile(rb'(?:https?|ftp|wss?)://[A-Za-z0-9._~:/?#\[\]@!$&\'()*+,;=%-]{4,200}')
WIDE_URL = re.compile(rb'(?:h\x00t\x00t\x00p\x00(?:s\x00)?|f\x00t\x00p\x00):\x00/\x00/\x00(?:[\x20-\x7e]\x00){4,200}')
IPV4 = re.compile(rb'(?<![0-9.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![0-9.])')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


ROOTS = Path(__file__).resolve().parent / 'roots'
# The code-signing roots Windows trusts and the Linux bundle lacks (roots/README.md), by SHA-1.
ROOT_FINGERPRINTS = {
    'microsoft-root-ca-2011.pem': '8F43288AD272F3103B6FB1428485EA3014C0BCFE',
    'microsoft-root-ca-2010.pem': '3B1EFD3A66EA28B16697394703A72CA340A05BD5',
    'comodo-aaa-certificate-services.pem': 'D1EB23A46D17D68FD92564C2F1F1601764D8E349',
}
SYSTEM_BUNDLE = Path('/etc/ssl/certs/ca-certificates.crt')
_bundle = None


def ca_bundle():
    """The system bundle plus the checked code-signing roots, in one file (made once)."""
    global _bundle
    if _bundle:
        return _bundle
    import base64
    import tempfile
    parts = [SYSTEM_BUNDLE.read_text()] if SYSTEM_BUNDLE.exists() else []
    for name, expected in ROOT_FINGERPRINTS.items():
        pem = (ROOTS / name).read_text()
        body = ''.join(line for line in pem.splitlines() if line and not line.startswith('-----'))
        actual = hashlib.sha1(base64.b64decode(body)).hexdigest().upper()
        if actual != expected:
            raise SystemExit(f'{name}: fingerprint {actual}, expected {expected}')
        parts.append(pem)
    handle = tempfile.NamedTemporaryFile('w', suffix='.pem', delete=False)
    handle.write('\n'.join(parts))
    handle.close()
    _bundle = handle.name
    return _bundle


def signature(path):
    """(status, signer, digest_ok) from osslsigncode, offline (no revocation lists fetched).
    status: 'valid' (the file's digest matches its signature and the chain reaches a trusted root),
    'digest-only' (the digest matches; the chain could not be completed here), 'invalid', 'unsigned'
    or 'unchecked' (no osslsigncode)."""
    tool = shutil.which('osslsigncode')
    if not tool:
        return 'unchecked', '', False
    bundle = ca_bundle()
    command = [tool, 'verify', '-ignore-cdp', '-CAfile', bundle, '-TSA-CAfile', bundle, '-in', str(path)]
    result = subprocess.run(command, capture_output=True, text=True, errors='replace')
    text = result.stdout + result.stderr
    if 'No signature found' in text:
        return 'unsigned', '', False
    current = re.search(r'Current message digest\s*:\s*([0-9A-F]+)', text)
    calculated = re.search(r'Calculated message digest\s*:\s*([0-9A-F]+)', text)
    digest_ok = bool(current and calculated and current.group(1) == calculated.group(1))
    signer = ''
    match = re.search(r'Signer #0:\s*\n\s*Subject: (.+?)\n', text)
    if match:
        signer = match.group(1).strip()
    if 'Signature verification: ok' in text and digest_ok:
        return 'valid', signer, True
    # Offline, revocation lists cannot be fetched (osslsigncode then fails even with a complete chain),
    # and short-lived signing certificates may have expired since: like Windows, the chain is checked
    # at the signature's timestamp, and the result says that revocation was not checked.
    stamp = re.search(r'Timestamp time: (.+? GMT)', text)
    if digest_ok and stamp:
        import calendar
        import time
        when = calendar.timegm(time.strptime(stamp.group(1), '%b %d %H:%M:%S %Y GMT'))
        again = subprocess.run([*command[:2], '-ignore-timestamp', '-time', str(when), *command[2:]],
                               capture_output=True, text=True, errors='replace')
        out = again.stdout + again.stderr
        if 'Signature verification: ok' in out:
            return 'valid (chain checked at the timestamp)', signer, True
        if 'Signing certificate chain verified using:' in out and 'Error:' not in out and \
                'PKCS7_verify error' not in out:
            return 'chain valid at the timestamp (revocation not checked offline)', signer, True
    return ('digest-only' if digest_ok else 'invalid'), signer, digest_ok


def imports(pe):
    names, delayed = [], []
    for entry in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) or []:
        names.append(entry.dll.decode(errors='replace').lower())
    for entry in getattr(pe, 'DIRECTORY_ENTRY_DELAY_IMPORT', []) or []:
        delayed.append(entry.dll.decode(errors='replace').lower())
    return sorted(set(names)), sorted(set(delayed))


def strings_of_interest(data):
    urls = {m.decode(errors='replace') for m in URL.findall(data)}
    urls |= {m.replace(b'\x00', b'').decode(errors='replace') for m in WIDE_URL.findall(data)}
    ips = {m.decode() for m in IPV4.findall(data)}
    # Version numbers look like addresses (1.2.3.4): keep only the plausible public ones for review.
    ips = {ip for ip in ips if not ip.startswith(('0.', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.'))
           or ip.startswith(('8.8.', '1.1.1.'))}
    return sorted(urls), sorted(ips)


def review(path):
    data = path.read_bytes()
    report = {'file': str(path), 'bytes': len(data), 'sha256': sha256(path)}
    try:
        pe = pefile.PE(data=data, fast_load=False)
    except pefile.PEFormatError as error:
        report['error'] = f'not a PE file: {error}'
        return report
    report['machine'] = hex(pe.FILE_HEADER.Machine)
    report['imports'], report['delay_imports'] = imports(pe)
    report['network_imports'] = sorted(set(report['imports'] + report['delay_imports']) & NETWORK_DLLS)
    report['signature'], report['signer'], report['digest_matches_signature'] = signature(path)
    report['urls'], report['ipv4'] = strings_of_interest(data)
    return report


def files(arguments):
    for argument in arguments:
        path = Path(argument)
        if path.is_dir():
            yield from sorted(p for p in path.rglob('*') if p.suffix.lower() in ('.dll', '.exe') and p.is_file())
        else:
            yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('paths', nargs='+')
    parser.add_argument('--json', type=Path, help='write the full report here')
    args = parser.parse_args()
    reports = [review(path) for path in files(args.paths)]
    for r in reports:
        print(f"{Path(r['file']).name}: {r['bytes']} bytes sha256 {r['sha256']}")
        if 'error' in r:
            print(f"  {r['error']}")
            continue
        print(f"  signature: {r['signature']} {r['signer']}")
        print(f"  network imports: {', '.join(r['network_imports']) or 'none'}")
        print(f"  imports: {', '.join(r['imports'])}")
        if r['delay_imports']:
            print(f"  delay imports: {', '.join(r['delay_imports'])}")
        if r['urls']:
            print(f"  urls ({len(r['urls'])}): {'; '.join(r['urls'][:25])}")
        if r['ipv4']:
            print(f"  ipv4: {', '.join(r['ipv4'][:25])}")
    if args.json:
        args.json.write_text(json.dumps(reports, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
