# DTSJCB
https://dtsconnex.com/dts-bundle#bookademo

## Tokenized KYC checkpoint schemas

The templates in `schemas/` store an `email_hash` and an external
`credential_reference`; they intentionally do not store raw email addresses,
passwords, payment data, or identity documents.

- `schemas/kyc_checkpoint_bigquery.json` — BigQuery table schema
- `schemas/kyc_checkpoint_spanner.sql` — Cloud Spanner DDL
- `docs/deployment-checklist.md` — review-only deployment checklist

## Local PySpark export

`pyspark_zone_registry.py` reads the ZIP registry and writes Spark JSON output.
Install PySpark in the active environment, then run:

```bash
python3 -m pip install pyspark
python3 pyspark_zone_registry.py data/zone_registry.json
```

The output is a Spark JSON directory containing one record per registered ZIP
code. The default output path is `data/zone_registry.json`.

## Domain scoring records

Transcribed from user-provided data; values have not been independently verified.

```json
[
  {
    "Domain": "14.143.41.153",
    "Total Score": 8,
    "Technical (/40)": 8,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "10/4/2026"
  },
  {
    "Domain": "cockroachlabs.cloud",
    "Total Score": 15,
    "Technical (/40)": 15,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "10/8/2026"
  },
  {
    "Domain": "en.bancatransilvania.ro",
    "Total Score": 8,
    "Technical (/40)": 8,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "gam.onl",
    "Total Score": 40,
    "Technical (/40)": 27,
    "Entity (/30)": 9,
    "Answer (/30)": 4,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "8/5/2026"
  },
  {
    "Domain": "inhell.com",
    "Total Score": 8,
    "Technical (/40)": 8,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "international.nubank.com.br",
    "Total Score": 64,
    "Technical (/40)": 38,
    "Entity (/30)": 9,
    "Answer (/30)": 17,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "jackysplayhouse.simdif.com",
    "Total Score": 41,
    "Technical (/40)": 26,
    "Entity (/30)": 5,
    "Answer (/30)": 10,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "11/18/2026"
  },
  {
    "Domain": "playboy.co.th",
    "Total Score": 49,
    "Technical (/40)": 24,
    "Entity (/30)": 6,
    "Answer (/30)": 19,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "10/21/2026"
  },
  {
    "Domain": "trade.padre.gg",
    "Total Score": 26,
    "Technical (/40)": 17,
    "Entity (/30)": 9,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "2/8",
    "Last Checked": "8/5/2026"
  },
  {
    "Domain": "www.200amsterdam.com",
    "Total Score": 53,
    "Technical (/40)": 29,
    "Entity (/30)": 21,
    "Answer (/30)": 3,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.americanexpress.com",
    "Total Score": 15,
    "Technical (/40)": 15,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "10/21/2026"
  },
  {
    "Domain": "www.cinemax.com",
    "Total Score": 47,
    "Technical (/40)": 30,
    "Entity (/30)": 9,
    "Answer (/30)": 8,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "11/18/2026"
  },
  {
    "Domain": "www.discover.com",
    "Total Score": 52,
    "Technical (/40)": 27,
    "Entity (/30)": 12,
    "Answer (/30)": 13,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "9/4/2026"
  },
  {
    "Domain": "www.en.bancatransilvania.ro",
    "Total Score": 8,
    "Technical (/40)": 8,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.genesisbank.com",
    "Total Score": 51,
    "Technical (/40)": 23,
    "Entity (/30)": 17,
    "Answer (/30)": 11,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.gls.de",
    "Total Score": 70,
    "Technical (/40)": 30,
    "Entity (/30)": 19,
    "Answer (/30)": 21,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "8/21/2026"
  },
  {
    "Domain": "www.hxb.com.cn",
    "Total Score": 8,
    "Technical (/40)": 8,
    "Entity (/30)": 0,
    "Answer (/30)": 0,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "10/8/2026"
  },
  {
    "Domain": "www.jcb.jp",
    "Total Score": 44,
    "Technical (/40)": 22,
    "Entity (/30)": 11,
    "Answer (/30)": 11,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "9/20/2026"
  },
  {
    "Domain": "www.mastercard.com.tr",
    "Total Score": 48,
    "Technical (/40)": 24,
    "Entity (/30)": 9,
    "Answer (/30)": 15,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "8/24/2026"
  },
  {
    "Domain": "www.penthouse.com",
    "Total Score": 48,
    "Technical (/40)": 22,
    "Entity (/30)": 19,
    "Answer (/30)": 7,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.playgirl.com",
    "Total Score": 60,
    "Technical (/40)": 27,
    "Entity (/30)": 23,
    "Answer (/30)": 10,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.visa.com.tw",
    "Total Score": 40,
    "Technical (/40)": 27,
    "Entity (/30)": 6,
    "Answer (/30)": 7,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.visa.ro",
    "Total Score": 40,
    "Technical (/40)": 27,
    "Entity (/30)": 6,
    "Answer (/30)": 7,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  },
  {
    "Domain": "www.xvideos.com",
    "Total Score": 33,
    "Technical (/40)": 25,
    "Entity (/30)": 0,
    "Answer (/30)": 8,
    "AI Crawlers Allowed": "8/8",
    "Last Checked": "12/1/2026"
  }
]
```
