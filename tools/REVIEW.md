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
| Shrink a video | MediaRecorder at a computed bitrate for a 16/25/50 MB goal. Records in real time. |
| Post planner | Week grid, ideas backlog, .ics with reminders, CSV. Saved in localStorage. |
| Banner maker | YouTube, LinkedIn, X, Facebook, with cut-off guides. |
| Collage maker | 2 to 9 photos, templates for each count. |

Also: a colour wheel and photo backgrounds everywhere a colour is picked (`K.colors`), a QR maker with styles that all scan (alignment patterns stay solid), an on-slide toolbar in the carousel designer, sticky action bars on phones, and bigger tap targets.

**Research-based numbers:** engagement medians by follower tier (Socialinsider, Rival IQ, HypeAuditor) and India/US rate curves (Collabstr, influencer-agency rate cards). Revisit them yearly.

**Cost:** models load from the Hugging Face CDN and code from jsDelivr, so GitHub Pages only serves the small pages. All the work runs on the visitor's device.

**After every build:** run `node tools/_share.js` (with PLAYWRIGHT set) to refresh the share images.

## Round 5 (29 December 2026)

- **Follow button maker:** 14 apps, 8 styles, website code (plain HTML, nothing loaded from elsewhere), one PNG or each button as its own PNG for email signatures.
- **Collage maker:** up to 16 layouts for each photo count, made from rows, columns and one-big-photo patterns.
- **Carousel designer:** "Flow across slides" (line, wave, circles on the edges) and a background photo that can stretch across all slides.
- **Saving on phones:** files go to a sheet with "Save to Photos" (the phone's share menu), because plain downloads land in Files or Downloads and iPhones show no alert. Instagram's in-app browser gets a note to open the page in a real browser.

- **Four new tools, chosen from research:** Giveaway picker (Iconosquare reports 52K users of theirs; Gleam and CommentPicker cap free draws at 200 comments, ours has no cap), YouTube thumbnail downloader (vidIQ, CapCut and many others offer one; i.ytimg.com and oEmbed allow cross-site use), Video frame grabber (sharpest-frame finder by Laplacian variance), and Meme maker (the fun one: classic, caption, two-photo, poster).
- **Compact controls:** choices sit in one segmented track; outside side panels each setting is one row with the label on the left. Side panels keep labels above with full-width tracks.
- **Tools page:** a "Popular right now" row (swipes on phones).

## Next ideas

- Link to Ko-fi once the account exists.
- Video to GIF (needs a small GIF encoder such as gifenc, MIT).
- Hook and caption checker for reels (on-screen text length, safe zones) only if creators ask for it.

Ideas that failed the bar: hashtag generators (they don't help reach), "best time to post" (we have no real data), link-in-bio pages (they need hosting), fancy-font bio text, DP checkers, background remover (built, then removed on 2026-12-29: small in-browser models cut out worse than the free apps people already use, and the download was large).

## Round 6 (2026-12-29)
- Shared bold pattern engine (K.pattern / K.patterns): rings, waves, arcs, stripes, sunburst, blobs, zigzag, ribbon. Tone on tone, continuous across slides.
- Patterns in: text to post, carousel designer (replaces the old repeating backgrounds; Finish = plain/grain/glow), banner maker (+ accent glow), QR backdrop, LinkedIn carousel, giveaway winner post.
- Auto captions: Effect (none, pop in, slide up, bounce, word by word) and two new styles (Neon, 3D). The box grows word by word.
- Popular cards on the hub are now equal height.

## Round 7 (2026-12-29): bulk tools and honest engagement
- New: Convert to JPG (/heic-to-jpg/, bulk HEIC/PNG/WebP/AVIF → JPG/PNG/WebP, rename), Photos to PDF (drag order, A4/Letter/photo-shaped pages, 1/2/4 per page, ~300 dpi), Bulk QR codes (list → zip of PNGs + A4 print sheet of 2–24 cards).
- HEIC now opens in every tool: K.bitmap falls back to vendor/heic-to.js (LGPL, loaded only when the browser can't decode HEIC itself; Safari can).
- Upgrades: Resize for every app takes many images (own focus dot each, folder per image in the zip); Fit to Instagram has Crop to fill; Make photos smaller can rename.
- Engagement rate: added an under-1K band (estimate, ~6% IG) and 1K–10K (~3%), plus a note that tiny accounts run high. Rate calculator ignores engagement under 1K followers and, when views are given, lets engagement move the price only ±8% (was up to +35%).
- Left out: bulk metadata stripper (it would remove AI labels too).

## Round 8: proposals, letters, menus

- **Proposal maker** (new): clean proposal and quote PDFs. Big padding, round corners, 6 themes, 4 font pairs, packages, price table with auto total, timeline, sign-off with clickable email, phone and links in the PDF. Sections never split badly across pages. No fake testimonials in templates, no watermark.
- **Letter post** (new): letters as carousel slides on lined, cream, grid, airmail, kraft, blush or night paper, with tape and a stamp. Lines snap to the ruling. A long letter carries on to the next slide, and the sign-off never ends up alone.
- **Menu maker** (new): café menu and brand slides with 6 complete themes (café doodle, chalkboard, bakery, kraft, bold, minimal), 10 colourways and original line doodles. Headings fall back to the ink colour when the main colour barely shows.
- Landing page: a Kazama Kit band between Drawings and Prices with popular tools. It's a card, not a second floating button, so it doesn't crowd the "Why a website?" house.
- Menu maker: upload your own drawing or logo (white paper removed, optional recolour) in place of the doodles; bold background patterns; a background photo behind cover, quote and hours, with menu slides on a paper card so prices stay readable.
- Letter post: reworked into 7 quiet styles (cream serif, typewriter, handwritten, lined note, soft blush, sage, night). Desk, tape and stamp moved into Extras and off by default. The sign-off always carries at least two lines with it.
- Proposal maker: the side panel no longer scrolls sideways on laptops (wider panel, template buttons wrap). Logo upload: top right of the cover and small in every page footer.
