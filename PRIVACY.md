# Privacy Policy

This privacy policy describes how the **OffMedian** plugin for Dify handles data.

## What the plugin sends

When a Dify Workflow, Chatflow, or Agent invokes an OffMedian tool (or validates credentials), the plugin sends HTTPS requests to the OffMedian API (`https://offmedian.com/api/v1/*`) containing:
- The query parameters or X creator handle supplied as tool inputs (such as `window`, `domain`, `subDomain`, `sort`, `lang`, `q`, `handle`, or `date`)
- Your OffMedian Bearer API key in the `Authorization` HTTP header

No other third party receives data from this plugin.

## What the plugin collects, stores, or logs

The plugin itself does not collect, store, persist, or log any user queries or personal data. It holds no local database and writes no files between invocations. Your API key is stored by Dify as an encrypted provider credential.

## How OffMedian processes requests

OffMedian processes API requests to return public X creator, topic, hot post, and daily digest analytics and records operational account/usage metadata (endpoint, timestamp, and rate-limit/quota counters) for plan enforcement and abuse prevention. See OffMedian's privacy policy at https://offmedian.com/privacy.

## Contact

Questions about this privacy policy: support@offmedian.com
