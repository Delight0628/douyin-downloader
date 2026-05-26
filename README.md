# douyin-downloader

A WorkBuddy Skill for downloading Douyin (TikTok China) videos without watermark.

## How It Works

1. Opens the video page in a headless Edge browser via Playwright
2. Intercepts the `/aweme/v1/web/aweme/detail/` XHR API response
3. Extracts `playAddr -> urlList` CDN video URLs from JSON data
4. Downloads the video using browser fetch (inherits session auth automatically)

## Requirements

- Python 3.8+
- [Playwright](https://playwright.dev/python/) (`pip install playwright`)
- System Edge browser (auto-detected via `channel='msedge'`)

## Installation as WorkBuddy Skill

Copy the entire `douyin-downloader/` folder to `~/.workbuddy/skills/douyin-downloader/`.

```
~/.workbuddy/skills/douyin-downloader/
├── SKILL.md                    # Skill metadata and instructions
└── scripts/
    └── douyin_download.py      # Core download script
```

## Standalone Usage

```bash
# Install dependencies
pip install playwright

# Download a video
python douyin_download.py "https://v.douyin.com/lY-FLSvVfCY/"

# With custom output directory
python douyin_download.py "https://www.douyin.com/video/7629152534262844681" ./videos

# Debug mode (saves API response + screenshot)
python douyin_download.py "https://v.douyin.com/xxx/" ./output --debug
```

## Filename Convention

Downloaded videos follow this naming pattern:

```
{author}_{title_shortened}_{aweme_id}.mp4
```

Example: `龙虾噜噜_为什么中转站能有50的净利润_7629152534262844681.mp4`

## Supported URL Formats

| Format | Example |
|--------|---------|
| Share link | `https://v.douyin.com/lY-FLSvVfCY/` |
| Direct link | `https://www.douyin.com/video/7629152534262844681` |
| Text share | Any link containing `douyin.com/video/` or `v.douyin.com/` |

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| No API data captured | Login wall / captcha | Run with `--debug` flag |
| File too small (< 100KB) | Wrong URL selected | Check debug API JSON |
| `msedge` channel error | Edge not installed | Install Edge or use Chromium |
| Timeout on download | Slow CDN / large file | Increase timeout in script |

## License

MIT
