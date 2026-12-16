# OffMedian Dify Plugin

Dify tool plugin for **[OffMedian](https://offmedian.com)** — a bilingual (EN + ZH) X (Twitter) outlier radar, macro trend analytics, 9-dimensional creator directory, and daily signal digest platform.

## Included Tools

1. **Get Hot Posts (`get_hot_posts`)** — Query high-outlier X posts and self-reply threads (`GET /api/v1/hot-posts`).
2. **Get Rising Topics (`get_rising_topics`)** — Fetch rising & AI-synthesized topic clusters, domain/sub-sector/product mindshare, EN-to-ZH signal lag, and format benchmarks (`GET /api/v1/topics`).
3. **Search Creators (`search_creators`)** — Search and rank tracked public X creators by domain, tier, language, 9-dimensional tags, and efficiency metrics (`GET /api/v1/creators`).
4. **Get Creator Profile (`get_creator_profile`)** — Inspect a creator's full profile, 9-dimensional tags, EarlyLore portfolio, AI dossier, and top hits (`GET /api/v1/creators/{handle}`).
5. **Get Daily Digest (`get_daily_digest`)** — Retrieve the compiled daily bilingual signal digest issue by UTC date or latest (`GET /api/v1/daily`).

## Setup & Authentication

1. Package or install the plugin from [github.com/offmedian/dify-plugin-offmedian](https://github.com/offmedian/dify-plugin-offmedian) while Dify Marketplace submission ([PR #4328](https://github.com/langgenius/dify-plugins/pull/4328)) is pending review.
2. Sign in at [https://offmedian.com/agent](https://offmedian.com/agent) and create a personal API key (`om_live_...`).
3. Open **Authorize** on the OffMedian plugin in Dify and paste your `om_live_...` API key. Dify validates credentials against `GET https://offmedian.com/api/v1/daily`.

## Connection & Links

- **Source Repository:** https://github.com/offmedian/dify-plugin-offmedian
- **OffMedian Platform:** https://offmedian.com
- **Agent & API Hub:** https://offmedian.com/agent
- **OpenAPI Spec:** https://offmedian.com/openapi.json
- **Support Contact:** support@offmedian.com

## License

[MIT](LICENSE)
