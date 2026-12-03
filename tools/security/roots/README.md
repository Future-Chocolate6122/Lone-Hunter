# Code-signing roots for `review_binaries.py`

Windows trusts these roots for code signing; the Linux CA bundle does not carry them, so
`osslsigncode` cannot complete the chain of AMD's (Sectigo → AAA Certificate Services) and
Microsoft's signatures without them. Public certificates, checked by their well-known SHA-1
fingerprints before they were added:

| File | Subject | SHA-1 |
|---|---|---|
| `microsoft-root-ca-2011.pem` | Microsoft Root Certificate Authority 2011 | `8F43288AD272F3103B6FB1428485EA3014C0BCFE` |
| `microsoft-root-ca-2010.pem` | Microsoft Root Certificate Authority 2010 | `3B1EFD3A66EA28B16697394703A72CA340A05BD5` |
| `comodo-aaa-certificate-services.pem` | Comodo AAA Certificate Services | `D1EB23A46D17D68FD92564C2F1F1601764D8E349` |

The review tool checks these fingerprints again every time it loads them.
