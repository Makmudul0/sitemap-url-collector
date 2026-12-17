# sitemap-url-collector

Collect urls from a public sitemap.xml (or sitemap index) into a clean csv.

I made this for the boring first step of a lot of scraping jobs: get the
full list of pages from a site first, then decide what to scrape. Sitemaps
are public and made for this, so no crawling every page just to find urls.

## What it does

- reads a normal `sitemap.xml`
- follows a sitemap index into its child sitemaps
- handles `.xml.gz` sitemaps
- removes duplicate urls
- skips a broken child sitemap instead of stopping the whole run
- saves `url`, `lastmod` and `source_sitemap` to csv

No extra packages needed, only Python 3 standard library.

## Usage

```bash
python3 sitemap_collector.py https://www.sitemaps.org/sitemap.xml -o urls.csv
```

First 10 urls only:

```bash
python3 sitemap_collector.py https://www.sitemaps.org/sitemap.xml --limit 10
```

Big site with many child sitemaps, cap how many to read:

```bash
python3 sitemap_collector.py https://wordpress.org/sitemap.xml --max-sitemaps 5 -o urls.csv
```

## Output

```csv
url,lastmod,source_sitemap
https://www.sitemaps.org/,2016-11-21,https://www.sitemaps.org/sitemap.xml
https://www.sitemaps.org/protocol.html,2022-12-15,https://www.sitemaps.org/sitemap.xml
```

See `sample_output.csv` for a small real run.
