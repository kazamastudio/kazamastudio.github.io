# Kazama Kit: creator review (2026-12-28)

The bar: a tool earns its place only if creators already search for it and would use it **every week**, for posting or for brand deals. Once-a-year jobs and novelty tools are out.

## Cut

| Tool | Why it went |
|---|---|
| Caption formatter | Instagram keeps line breaks fine now. Nobody searches for this weekly. |
| Bio fonts | Novelty. Bad for screen readers and search. |
| Full photo DP | You set a profile photo once a year. |
| Profile picture maker | Same: once a year, not a creator workflow. |
| Facebook cover checker | Covers change rarely, and Facebook isn't where most creators publish. |

The WhatsApp and Facebook app pages went too, because those aren't where creators publish. Their tools stay in the kit under common tools.

## Added

| Tool | Why |
|---|---|
| Video to vertical | Repurposing landscape clips into Reels, Shorts and TikTok is the most common creator job. Paid tools add watermarks or limit minutes. This one has neither. |
| Reel cover maker | Covers decide what new visitors watch on a grid. Needed for every reel. |
| Brand deal rate calculator | "What do I charge?" comes up for every brand email. It uses views × price per 1,000 views, with engagement, usage rights, exclusivity and market added. |
| Media kit maker | Every brand pitch needs one. Saved in the browser, so a monthly update takes a minute. |
| Carousel designer | Carousels get saved and shared the most, and creators make them in Canva. Eight layouts, eight themes plus custom colours, four font pairs, five backgrounds, plain/bold/dark per slide, *stars* to highlight words, up to 20 slides as a zip of 1080 × 1350 PNGs. Added 2026-12-28. |

## Improved

- **Post as image:** `---` between parts makes a numbered carousel (the "text thread as carousel" format).
- **Thumbnail preview:** compare two thumbnails A and B in every YouTube view.
- **Safe zones:** TikTok, Shorts and WhatsApp status added earlier.
- **All tools:** on laptops the settings panel fits the screen and scrolls on its own, and the main button stays pinned, so no control hides below the fold.

## Kept, and why

| Tool | Use |
|---|---|
| Fit to Instagram, Panorama carousel, Grid maker, Feed preview | Instagram posting basics, used weekly. |
| Resize for every app, Make photos smaller | Repurposing and upload limits. |
| Thumbnail preview, Chapters checker | Every YouTube upload. |
| Thread splitter, Post as image | X and Threads posting, and turning posts into Instagram content. |
| LinkedIn carousel PDF | The most-used LinkedIn format, and it needs a PDF. |
| Before and after, Watermark | Makeover, fitness and editing creators; photographers. |
| Engagement rate, Safe zones, AI label checker, Character counter | Checks done before posting or pitching. |
| QR code, WhatsApp link | Creators who sell (courses, products, bookings). Kept as common tools. |

## Built in round 4 (December 2026)

| Tool | Notes |
|---|---|
| Auto captions | Whisper tiny/base `_timestamped` (MIT) via Transformers.js 3.8.1 from jsDelivr. Word timings, editable captions, 4 styles, .srt and burned-in MP4. Phones default to tiny (40 MB). |
| Remove background | BiRefNet_lite fp16 (MIT, 115 MB) on WebGPU, else ORMBG q8 (Apache 2.0, 44 MB) on the processor, MODNet for people. If the GPU fails, it sets a flag, keeps the photo in IndexedDB and reloads (the AI engine can't recover on the same page). |
| Shrink a video | MediaRecorder at a computed bitrate for a 16/25/50 MB goal. Records in real time. |
| Post planner | Week grid, ideas backlog, .ics with reminders, CSV. Saved in localStorage. |
| Banner maker | YouTube, LinkedIn, X, Facebook, with cut-off guides. |
| Collage maker | 2 to 9 photos, templates for each count. |

Also: a colour wheel and photo backgrounds everywhere a colour is picked (`K.colors`), a QR maker with styles that all scan (alignment patterns stay solid), an on-slide toolbar in the carousel designer, sticky action bars on phones, and bigger tap targets.

**Research-based numbers:** engagement medians by follower tier (Socialinsider, Rival IQ, HypeAuditor) and India/US rate curves (Collabstr, influencer-agency rate cards). Revisit them yearly.

**Cost:** models load from the Hugging Face CDN and code from jsDelivr, so GitHub Pages only serves the small pages. All the work runs on the visitor's device.

**After every build:** run `node tools/_share.js` (with PLAYWRIGHT set) to refresh the share images.

## Next ideas

- Link to Ko-fi once the account exists.
- Hook and caption checker for reels (on-screen text length, safe zones) only if creators ask for it.

Ideas that failed the bar: hashtag generators (they don't help reach), "best time to post" (we have no real data), link-in-bio pages (they need hosting), fancy-font bio text, DP checkers.
