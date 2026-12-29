"""Kazama Kit page builder.

Run:  python tools/_build.py
It writes tools/index.html (the hub), tools/<slug>/index.html for every tool in TOOLS,
tools/CATALOG.md, and adds the tool pages to /sitemap.xml.

To add a tool: write tools/_src/<slug>.html (the tool's markup and its <script>),
add an entry to TOOLS below, move it out of PLANNED, and run this again.
"""
import datetime, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://kazamastudio.github.io'

ICONS = {
 'gift': '<rect x="3.5" y="9" width="17" height="11" rx="2"/><path d="M2.5 9h19v3.5h-19zM12 9v11M12 9c-1.5-3.5-5.5-4.5-6-2s3 2 6 2zM12 9c1.5-3.5 5.5-4.5 6-2s-3 2-6 2z"/>',
 'ytdl': '<rect x="2.5" y="4" width="19" height="12" rx="3.5"/><path d="m10 7.5 4 2.5-4 2.5z"/><path d="M12 18.5v3M9.5 20l2.5 2 2.5-2"/>',
 'frame': '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4"/><circle cx="12" cy="12" r="2.2"/>',
 'meme': '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M7 7.5h10M7 16.5h10"/><path d="M9 12.5c.8 1 1.8 1.5 3 1.5s2.2-.5 3-1.5"/><path d="M9.5 10.3v.01M14.5 10.3v.01"/>',
 'cta': '<rect x="2.5" y="6" width="15" height="8" rx="4"/><path d="m13 12 7.5 3-3.2 1.2L16 19.5z"/>',
 'fit': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8.5h6v7H9z"/>',
 'carousel': '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M9 6v12M15 6v12"/>',
 'grid': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18"/>',
 'feed': '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="9" rx="1.5"/><rect x="3" y="15" width="7" height="6" rx="1.5"/><rect x="14" y="15" width="7" height="6" rx="1.5"/>',
 'safe': '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M6 6.5h12M6 16.5h12M15 9.5v4"/>',
 'count': '<path d="M5 9h14M5 15h14M10 4 8 20M16 4l-2 16"/>',
 'thread': '<rect x="4" y="3" width="16" height="7" rx="2"/><rect x="4" y="14" width="16" height="7" rx="2"/><path d="M12 10v4"/>',
 'ai': '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.4 7.5 9.5 4.3-1.1 7.5-4.9 7.5-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
}
ICONS.update({
 'letter': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6 8.5-6"/>',
 'menu': '<path d="M7 3v8a2 2 0 0 0 2 2v8M5 3v5M9 3v5M17 3c-2 0-3 3-3 7h3v11"/>',
 'prop': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><rect x="8" y="12" width="8" height="5" rx="1.5"/>',
 'conv': '<rect x="3" y="3" width="9" height="11" rx="2"/><rect x="12" y="10" width="9" height="11" rx="2"/><path d="M15 3.5h2.5A2.5 2.5 0 0 1 20 6v1.5M18.5 6 20 7.5 21.5 6M9 20.5H6.5A2.5 2.5 0 0 1 4 18v-1.5M2.5 18 4 16.5 5.5 18"/>',
 'ppdf': '<rect x="7" y="3" width="13" height="16" rx="2"/><path d="M4 7v12a2 2 0 0 0 2 2h10"/><path d="m9 15 3-3 2 2 2-2 2 2"/><circle cx="12" cy="8" r="1.4"/>',
 'qrs': '<rect x="2.5" y="2.5" width="8" height="8" rx="1.5"/><rect x="13.5" y="2.5" width="8" height="8" rx="1.5"/><rect x="2.5" y="13.5" width="8" height="8" rx="1.5"/><rect x="13.5" y="13.5" width="8" height="8" rx="1.5"/><path d="M5.5 5.5h2v2h-2zM16.5 5.5h2v2h-2zM5.5 16.5h2v2h-2zM16.5 16.5h2v2h-2z"/>',
 'banner': '<rect x="2.5" y="5" width="19" height="9" rx="2"/><circle cx="7" cy="16.5" r="3"/><path d="M12 9.5h6"/>',
 'collage': '<rect x="3" y="3" width="18" height="18" rx="2.5"/><path d="M11 3v18M11 12h10"/>',
 'cc': '<rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M10.5 10.2a2.5 2.5 0 1 0 0 3.6M17.5 10.2a2.5 2.5 0 1 0 0 3.6"/>',
 'vshrink': '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9.5 4.5 2.5-4.5 2.5z"/><path d="M8 2.5 12 4l4-1.5M8 21.5l4-1.5 4 1.5"/>',
 'cal': '<rect x="3" y="4.5" width="18" height="16.5" rx="2.5"/><path d="M3 9.5h18M8 2.5v4M16 2.5v4M7.5 13.5h3M7.5 17h6"/>',
 'deck': '<rect x="3.5" y="7" width="12" height="14" rx="2"/><path d="M8 3.5h10.5a2 2 0 0 1 2 2V16M7 12h5M7 15.5h3"/>',
 'wa': '<path d="M20 11.5a8.5 8.5 0 0 1-12.4 7.6L3.5 20.5l1.4-4A8.5 8.5 0 1 1 20 11.5z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5"/>',
 'qr': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><path d="M14 14h3v3h-3zM20 14v.01M14 20h.01M17 20h4v-3"/>',
 'pdf': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
 'resize': '<rect x="3" y="8" width="13" height="13" rx="2"/><path d="M12 3h9v9M21 3l-8 8"/>',
 'shrink': '<path d="M4 14h6v6M20 10h-6V4M14 10l7-7M3 21l7-7"/>',
 'mark': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m3 16 5-5 4 4 3-3 6 6"/><path d="M14 8.5h3"/>',
 'ba': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16"/><path d="M7 10v4M17 10l-2 2 2 2"/>',
 'post': '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8" cy="9" r="1.6"/><path d="M11 9h6M7 13h10M7 16h7"/>',
 'pfp': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="10" r="3"/><path d="M6.5 18.5a6.5 6.5 0 0 1 11 0"/>',
 'video': '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M3 8v8M21 8v8M10.5 9.5v5l4-2.5z"/>',
 'cover': '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M9 10h6M9 13h4"/>',
 'kit': '<rect x="4" y="3" width="16" height="18" rx="2"/><circle cx="9" cy="8.5" r="2"/><path d="M13 8h4M7 13h10M7 16.5h6"/>',
 'money': '<circle cx="12" cy="12" r="9"/><path d="M15 9.2c-.6-.8-1.7-1.2-3-1.2-1.7 0-3 .9-3 2.1 0 2.9 6 1.4 6 4.1 0 1.3-1.3 2.1-3 2.1-1.4 0-2.6-.5-3.2-1.4M12 6.5V8M12 16.3v1.2"/>',
 'rate': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'yt': '<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>',
 'chap': '<path d="M4 6h.01M4 12h.01M4 18h.01M8 6h12M8 12h9M8 18h11"/>',
 'fb': '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M2.5 11h19"/><circle cx="8" cy="14" r="2.5"/>',
})
CATS = {'img': ('Photo & video', 'c-img'), 'txt': ('Text', 'c-txt'), 'link': ('Links & QR', 'c-link'), 'chk': ('Check & plan', 'c-chk')}

# Apps: key -> (name, icon, intro, facts)
APPS = {
 'instagram': ('Instagram', '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
   'Fit photos without cropping, split carousels and grids, plan your profile and check what covers your reels.',
   [('Feed post', '1080 × 1350 (4:5)'), ('Story and reel', '1080 × 1920 (9:16)'), ('Profile grid', 'shows a 3:4 crop'), ('Carousel', 'up to 20 photos'), ('Caption', '2,200 characters'), ('Bio', '150 characters')]),
 'whatsapp': ('WhatsApp', '<path d="M20 11.5a8.5 8.5 0 0 1-12.4 7.6L3.5 20.5l1.4-4A8.5 8.5 0 1 1 20 11.5z"/>',
   'Chat links, a full photo DP without cropping, QR codes for your shop, status safe zones and smaller photos.',
   [('Status', '1080 × 1920 (9:16)'), ('Chat link', 'wa.me/ + your number'), ('Status lasts', '24 hours'), ('Profile photo', 'shown as a circle')]),
 'youtube': ('YouTube', '<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>',
   'Preview your thumbnail, check your chapters, see what covers your Shorts, and get banner sizes right.',
   [('Thumbnail', '1280 × 720, under 2 MB'), ('Channel banner', '2560 × 1440'), ('Shorts', '1080 × 1920 (9:16)'), ('Title', '100 characters')]),
 'linkedin': ('LinkedIn', '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
   'Turn slides into a PDF carousel, size your banner and posts, and count your characters.',
   [('Document post', 'PDF, up to 300 pages'), ('Banner', '1584 × 396'), ('Link preview', 'about 1200 × 630'), ('Post', '3,000 characters')]),
 'x': ('X', '<path d="M5 4l14 16M19 4 5 20"/>',
   'Split long text into threads, turn posts into images, and get header and image sizes right.',
   [('Post', '280 characters'), ('Links', 'count as 23 characters'), ('Image', '1600 × 900 (16:9)'), ('Header', '1500 × 500')]),
 'threads': ('Threads', '<circle cx="12" cy="12" r="3.5"/><path d="M15.5 12v1.3a2.6 2.6 0 0 0 5.2 0V12a8.7 8.7 0 1 0-3.4 6.9"/>',
   'Threads, carousels, post images and character counts, made for Threads.',
   [('Post', '500 characters'), ('Carousel', 'up to 20 photos'), ('Tall photo', '1080 × 1350 (4:5)')]),
 'tiktok': ('TikTok', '<path d="M9 18V5l10-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="16" cy="16" r="3"/>',
   'TikTok safe zones, sizes, caption limits and your engagement rate.',
   [('Video', '1080 × 1920 (9:16)'), ('Caption', '4,000 characters'), ('Profile photo', 'shown as a circle')]),
 'facebook': ('Facebook', '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M21.5 20a6.5 6.5 0 0 0-4-6"/>',
   'Check your cover on phones and computers, then size posts, add watermarks and shrink photos for your page.',
   [('Cover', 'upload 1640 × 924'), ('Cover on computers', 'about 820 × 312'), ('Cover on phones', 'about 640 × 360'), ('Link preview', '1200 × 630'), ('Tall photo', '1080 × 1350 (4:5)')]),
}

TOOLS = [
 dict(slug='fit-to-instagram', apps=['instagram', 'facebook'], icon='fit', cat='img', name='Fit to Instagram',
  short='Post a whole photo at 4:5, 1:1 or 9:16 without cropping.',
  title='Fit a photo to Instagram without cropping (4:5, 1:1, 9:16)',
  h1='Fit any photo to Instagram, no cropping.',
  lede='Instagram cuts tall and wide photos to fit. This adds soft edges instead, blurred, plain or your colour, so the whole picture shows.',
  steps=[('Add photos', 'Drop one or many. Phone photos, screenshots, anything.'), ('Pick a size', '4:5 for the feed, 1:1 square, 9:16 for stories and reels.'), ('Download', 'Each photo comes out at 1080 pixels wide, ready to post.')],
  faq=[('Which size is best for the Instagram feed?', '4:5 (1080 × 1350). It takes up the most room on the screen, so people see more of your picture as they scroll.'),
       ('Why does Instagram crop my photos?', 'The feed only allows shapes between 4:5 tall and 1.91:1 wide. Anything outside that gets cut. Adding edges keeps the whole picture.'),
       ('Can it crop all my photos to the same shape instead?', 'Yes. Choose Crop to fill under Edges, then drag each photo to pick what stays in the frame.'),
       ('Will it lower the quality?', 'Photos are saved at 1080 pixels wide, the size Instagram shows, as high-quality JPG or PNG.'),
       ('Are my photos uploaded anywhere?', 'No. Everything happens inside your browser. Your photos never leave your phone or laptop.')]),
 dict(slug='carousel-designer', apps=['instagram', 'linkedin', 'tiktok'], icon='deck', cat='img', name='Carousel designer',
  short='Design a carousel from ready layouts, themes and fonts.',
  title='Instagram carousel maker: free carousel templates, layouts and fonts',
  h1='Design a carousel people swipe to the end.',
  lede='Pick a theme and fonts, then build each slide from ready layouts: a cover, lists, big numbers, quotes, photos and a save-and-follow ending.',
  steps=[('Start from the example', 'Six slides are ready. Change the words, or add and remove slides.'), ('Pick layouts and a theme', 'Each slide can be a cover, list, number, quote or photo. Themes and fonts change every slide at once.'), ('Download', 'Every slide as a 1080 × 1350 PNG in one zip, in the right order.')],
  faq=[('What size are the slides?', '1080 × 1350 (4:5), which fills the most screen on Instagram. 1:1 is there too.'),
       ('How many slides can I make?', 'Up to 20, the most Instagram allows in one carousel.'),
       ('How do I colour a word?', 'Put stars around it, like *this*. It turns the accent colour, or gets a highlight on bold slides.'),
       ('Can I use it for LinkedIn?', 'Yes. Download the slides, then turn them into a PDF with the LinkedIn carousel tool.'),
       ('Is my work saved?', 'Your words and design are saved in this browser. Photos are not saved, so add them again if you come back later.'),
       ('Are my photos uploaded?', 'No. Everything happens on your device.')]),
 dict(slug='carousel-splitter', apps=['instagram'], icon='carousel', cat='img', name='Panorama carousel',
  short='Cut one wide image into seamless carousel slides.',
  title='Panorama carousel splitter for Instagram (seamless slides)',
  h1='Turn one wide image into a seamless carousel.',
  lede='Cut a panorama or a long design into slides that line up perfectly when people swipe.',
  steps=[('Add a wide image', 'A panorama, a long banner or a design you made.'), ('Arrange it', 'Pick the number of slides, then drag and zoom. Move one slide on its own if you like.'), ('Post in order', 'Download the numbered slides and add them to one post, 1 first.')],
  faq=[('How many slides can a carousel have?', 'Instagram allows up to 20 photos in one carousel post.'),
       ('Why do my slides not line up?', 'Every slide must be the same shape and cut at the exact edge of the last one. This tool does both for you.'),
       ('Which shape should I pick?', '4:5 fills the most screen. 1:1 is safe if your image is not very tall.'),
       ('Can I move just one slide?', 'Yes. Choose One slide at a time, tap a slide and drag it. The seam with its neighbours may stop matching, so check the swipe preview.'),
       ('Are my images uploaded?', 'No. The cutting happens on your device.')]),
 dict(slug='grid-maker', apps=['instagram'], icon='grid', cat='img', name='Profile grid maker',
  short='Split one image into a 3-wide grid for your profile.',
  title='Instagram grid maker: split an image into a profile grid',
  h1='Split one image into a profile grid.',
  lede='Make one big picture across your profile. Choose the rows, and the tool numbers each piece in the order to post it.',
  steps=[('Add an image', 'Something bold that still reads when it is cut into pieces.'), ('Choose rows and drag', '1 to 4 rows of 3. Drag and zoom until the grid looks right.'), ('Post in order', 'Post number 1 first. It is the bottom-right piece, because new posts go to the top.')],
  faq=[('Does it work with the new rectangle grid?', 'Yes. Instagram’s profile grid now shows posts as 3:4 rectangles. Rectangles mode lines up with that, and squares mode is there for the old style.'),
       ('Why is post 1 the bottom-right piece?', 'New posts appear at the top-left of your profile and push older ones along. So the last piece you post ends up top-left.'),
       ('What size are the pieces?', 'Each piece is a 1080 × 1350 post, so it also looks good on its own in the feed.'),
       ('Are my images uploaded?', 'No. Everything stays on your device.')]),
 dict(slug='feed-preview', apps=['instagram'], icon='feed', cat='chk', name='Feed preview',
  short='See how your next posts look on your profile grid.',
  title='Instagram feed preview: plan your grid before you post',
  h1='See your grid before you post.',
  lede='Drop in your next posts, drag them around, and see how your profile will look. Nothing is posted and nothing is uploaded.',
  steps=[('Add your next posts', 'Add as many as you like. The first one is the newest.'), ('Drag to reorder', 'Move posts around until the grid feels right.'), ('Post in that order', 'Start from the last one, so the first ends up on top.')],
  faq=[('Is the grid shape right?', 'It uses the 3:4 rectangles Instagram shows on profiles now. You can switch to squares too.'),
       ('Can I see my new posts next to my old ones?', 'Yes. Add your new posts, then tap Add posts you’ve already shared and pick screenshots or photos of your recent posts.'),
       ('Can I change what part of a photo shows?', 'Tap a post and move it left, right, up or down. Instagram lets you adjust the grid crop when you post, so you can match it there.'),
       ('Does it save my plan?', 'Not yet. It lives in this tab, so keep it open while you post.'),
       ('Are my photos uploaded?', 'No. They stay in your browser.')]),
 dict(slug='safe-zones', apps=['instagram', 'tiktok', 'youtube', 'whatsapp'], icon='safe', cat='chk', name='Safe zones',
  short='See what buttons cover on reels, stories, TikTok and Shorts.',
  title='Safe zone checker for Reels, Stories, TikTok, Shorts and WhatsApp status',
  h1='Check what the buttons will cover.',
  lede='On reels, stories, TikTok, Shorts and WhatsApp status, buttons and captions sit on top of your video. See where they go before you post.',
  steps=[('Add a frame or video', 'An image, a screenshot or a short video clip.'), ('Pick where it goes', 'Instagram, TikTok, YouTube Shorts or WhatsApp status. Switch to App look to see buttons and text on top.'), ('Move your text', 'Keep words and faces inside the clear area.')],
  faq=[('How exact are the zones?', 'They are close guides based on common phone screens. Apps move things a little between phones and updates, so leave some room.'),
       ('Is TikTok different from Instagram?', 'Yes. TikTok covers more of the bottom, and YouTube Shorts puts its buttons lower. Pick the app to see its own zones.'),
       ('What about the reel cover on my profile?', 'Turn on Grid crop to see the part of a reel that shows on your profile grid.'),
       ('Is my video uploaded?', 'No. It plays from your device.')]),
 dict(slug='character-counter', apps=['instagram', 'x', 'threads', 'linkedin', 'youtube', 'tiktok'], icon='count', cat='txt', name='Character counter',
  short='Limits for Instagram, X, Threads, LinkedIn and more.',
  title='Character counter for Instagram, X, Threads and LinkedIn',
  h1='Will it fit? Count for every app.',
  lede='Type once and see how much room you have left on Instagram, X, Threads, LinkedIn, YouTube and TikTok.',
  steps=[('Type or paste', 'A caption, a bio, a post, a title.'), ('Watch the bars', 'Each app fills up as you type and turns red when you are over.'), ('Trim and copy', 'Cut until it fits, then copy.')],
  faq=[('Why is X’s count different?', 'X counts emoji and some letters as 2, and every link as 23, whatever its length. This counter does the same.'),
       ('Do emoji count as one?', 'On most apps, yes. A family or flag emoji is one character even though it is made of several pieces.'),
       ('What is the Instagram bio limit?', '150 characters.')]),
 dict(slug='thread-splitter', apps=['x', 'threads'], icon='thread', cat='txt', name='Thread splitter',
  short='Turn long text into a numbered thread for X or Threads.',
  title='Thread splitter: turn long text into an X or Threads thread',
  h1='Turn long text into a thread.',
  lede='Paste a long post and get it split into numbered posts that fit, broken at sentences, not in the middle of words.',
  steps=[('Paste your text', 'Notes, a blog post, a long caption.'), ('Pick the app', 'X, Threads or Bluesky. Each has its own limit.'), ('Copy each post', 'Copy them one by one as you post the thread.')],
  faq=[('Where does it split?', 'At blank lines first, then at the end of sentences, and only at words when a sentence is too long.'),
       ('Can I choose where a post ends?', 'Yes. Put a line with just --- where you want a new post to start.'),
       ('Can I turn off the numbers?', 'Yes. Pick 1/5 at the end, 1. at the start, or no numbers.'),
       ('What are the limits?', 'X 280, Threads 500 and Bluesky 300 characters per post.')]),
 dict(slug='ai-label-checker', apps=['instagram', 'facebook', 'tiktok', 'linkedin'], icon='ai', cat='chk', name='AI label checker',
  short='Find the tags that make Instagram say “AI info”.',
  title='AI label checker: will Instagram add “AI info” to my image?',
  h1='Will Instagram label this as AI?',
  lede='Some apps hide a note in your file saying AI was used, and Instagram reads it. Drop a file to see what it says and which app added it.',
  steps=[('Drop a file', 'An image or video you are about to post.'), ('Read the result', 'It shows any AI notes and which app wrote them.'), ('Decide', 'If you didn’t use AI, rebuild the flagged part. If you did, the label is fair.')],
  faq=[('Why did my design get an AI label?', 'Apps like Canva, Adobe and others add Content Credentials (C2PA) when an AI feature or AI image was used, even for one element like a background.'),
       ('Can this remove the label?', 'No, and it shouldn’t. If AI was used, the label is honest. If it wasn’t, swap the flagged part for your own work and export again.'),
       ('Does a clean result mean no label?', 'Not always. Some AI images carry invisible watermarks that only the platforms can read. This checks the notes inside the file.'),
       ('Is my file uploaded?', 'No. It is read on your device.')]),
 dict(slug='resize-all', apps=['instagram', 'youtube', 'x', 'linkedin', 'facebook', 'tiktok', 'whatsapp'], icon='resize', cat='img', name='Resize for every app',
  short='One image, every size: posts, stories, banners, thumbnails.',
  title='Resize an image for Instagram, YouTube, X, LinkedIn and Facebook at once',
  h1='One image. Every size, at once.',
  lede='Drop a poster, a photo or a whole shoot and get every image sized for Instagram, stories, YouTube, X, LinkedIn, Facebook and Pinterest in one download.',
  steps=[('Add images', 'A poster, an announcement, or many photos at once.'), ('Mark what matters', 'Drag the dot onto the face or the words. Each image keeps its own dot.'), ('Download the zip', 'Every size you picked, named so you can find them.')],
  faq=[('Which sizes are included?', 'Instagram post and square, stories and reels (also TikTok, Shorts and WhatsApp status), link previews, X post and header, LinkedIn banner, Facebook cover, YouTube thumbnail and banner, and a Pinterest pin.'),
       ('What if my image is a different shape?', 'Crop to fill keeps the part under the dot. Whole image adds soft blurred edges, so nothing is cut.'),
       ('Will the words on my poster get cut?', 'On very wide sizes like banners, maybe. Check the previews, move the dot, or switch to Whole image.'),
       ('Can I resize many images at once?', 'Yes. Add as many as you like. The zip has a folder for each image with every size inside.'),
       ('Is my image uploaded?', 'No. Every size is made on your device.')]),
 dict(slug='compress-image', apps=['whatsapp', 'instagram', 'facebook', 'linkedin', 'x'], icon='shrink', cat='img', name='Make photos smaller',
  short='Shrink photos for WhatsApp, email, forms and websites.',
  title='Compress images: make photos smaller without losing quality',
  h1='Make your photos smaller.',
  lede='Shrink photos so they send fast, fit upload limits and load quickly on your website, and still look the same.',
  steps=[('Add photos', 'One or many, straight from your phone.'), ('Pick a goal', 'Same look, smallest, or under a size like 500 KB.'), ('Compare and download', 'Drag across the photo to compare, then download.')],
  faq=[('Will people notice the difference?', 'With Same look, almost never. Drag across the preview to compare the original and the smaller one.'),
       ('A form says “under 200 KB”. Can it do that?', 'Yes. Choose Under a size and 200 KB. If a photo is very big, also pick a smaller longest side.'),
       ('JPG or WebP?', 'JPG works everywhere. WebP is smaller and good for websites, but some older apps can’t open it.'),
       ('Can it rename my photos?', 'Yes. Type a name like shopname and they download as shopname-01.jpg, shopname-02.jpg and so on.'),
       ('What about transparent PNGs?', 'Clear areas turn white, because JPG has no transparency.'),
       ('Are my photos uploaded?', 'No. They are shrunk on your device.')]),
 dict(slug='heic-to-jpg', apps=['whatsapp', 'instagram', 'facebook', 'linkedin', 'x'], icon='conv', cat='img', name='Convert to JPG',
  short='HEIC, PNG and WebP to JPG, many at once.',
  title='HEIC to JPG converter: convert iPhone photos in bulk, free',
  h1='Turn any photo into a JPG.',
  lede='Convert iPhone HEIC photos, PNG, WebP and more to JPG, PNG or WebP, as many as you like at once, and rename them in one go.',
  steps=[('Add photos', 'HEIC from an iPhone, PNG, WebP, AVIF, GIF or BMP. Hundreds at once is fine.'), ('Pick the format', 'JPG works everywhere. Choose a size limit and a name if you want.'), ('Download', 'One photo, or all of them in a zip.')],
  faq=[('Why won’t my iPhone photos upload?', 'iPhones save photos as HEIC, which many websites, forms and Windows apps can’t open. Converting them to JPG fixes it.'),
       ('Can I convert many photos at once?', 'Yes. Drop as many as you like. They are converted one after another and come back in one zip.'),
       ('Will the quality drop?', 'With Best, you won’t see a difference. Good makes the files smaller and still looks clean on phones.'),
       ('Can it rename them too?', 'Yes. Type a name like trip-goa and the files come out as trip-goa-01.jpg, trip-goa-02.jpg and so on.'),
       ('Are my photos uploaded?', 'No. Everything happens on your device. iPhone photos open with a small helper that loads the first time you need it.')]),
 dict(slug='photos-to-pdf', apps=['whatsapp', 'instagram', 'linkedin', 'facebook'], icon='ppdf', cat='img', name='Photos to PDF',
  short='Many photos into one PDF, in your order.',
  title='JPG to PDF: combine photos into one PDF, free and private',
  h1='Put your photos in one PDF.',
  lede='Turn photos into a single PDF for a menu, price list, portfolio or receipts. Drag the pages into order, pick A4 or Letter, and fit up to four photos on a page.',
  steps=[('Add photos', 'JPG, PNG, HEIC and more, as many as you need.'), ('Set the pages', 'Drag to reorder. Choose page size, margins and photos per page.'), ('Download the PDF', 'One file, ready to send on WhatsApp or email, or to print.')],
  faq=[('How do I change the page order?', 'Drag a page and drop it where you want it. The page numbers update as you go.'),
       ('Can I put several photos on one page?', 'Yes, 2 or 4 per page. Handy for receipts and ID copies.'),
       ('Will it print well?', 'Yes. Each photo is kept sharp, up to about 300 dots per inch on the page.'),
       ('Is there a page limit?', 'No. Very big batches just take a little longer on older phones.'),
       ('Are my photos uploaded?', 'No. The PDF is made on your device.')]),
 dict(slug='follow-buttons', apps=['instagram', 'youtube', 'tiktok', 'linkedin', 'x', 'threads', 'facebook', 'whatsapp'], icon='cta', cat='link', name='Follow button maker',
  short='Follow and subscribe buttons for your website, in 8 styles.',
  title='Social media follow buttons for your website: free HTML and PNG, 8 styles',
  h1='Follow buttons for your website.',
  lede='Instagram, YouTube, TikTok, WhatsApp and more, in 8 styles. Copy the code into your site, or download images for your email signature or app.',
  steps=[('Pick your apps', 'Tap the apps you are on and type your handle. The link is made for you.'), ('Choose a style', 'Solid, soft, outline, sticker and more, in each app’s colours or your own.'), ('Copy or download', 'Copy the code into your website, or download images for email and apps.')],
  faq=[('How do I add the buttons to my website?', 'Copy the code, then paste it into an HTML or embed block: “Custom HTML” in WordPress, “Embed code” in Wix, a “Code” block in Squarespace, or “Custom Liquid” in Shopify.'),
       ('Can I use them in my email signature?', 'Yes. Download “Each button”, add the images to your signature in Gmail or Outlook, and link each image to your profile.'),
       ('Do the buttons slow my site down?', 'No. They are a few lines of plain HTML with small built-in icons. Nothing loads from another site.'),
       ('Are the logos official?', 'They are simple drawn icons in each app’s colours, so they stay clear at small sizes. They link to your profiles; they do not mean the apps endorse you.'),
       ('Is it free?', 'Yes, with no sign-up. The buttons are yours to use anywhere.')]),
 dict(slug='bulk-qr-code', apps=['whatsapp', 'instagram', 'facebook'], icon='qrs', cat='link', name='Bulk QR codes',
  short='Many QR codes from a list, plus a print sheet.',
  title='Bulk QR code generator: many QR codes from a list, free',
  h1='Make many QR codes at once.',
  lede='Paste a list of links, one per line, and get a QR code for each, named and in your colours. Download them all, or print a sheet of cards for tables, products or events.',
  steps=[('Paste your list', 'One link per line, or a name, a comma, then the link. Paste straight from a spreadsheet.'), ('Pick a look', 'Square or round dots, your colours, the name under each code.'), ('Download or print', 'A zip of PNGs, or an A4 print sheet with 2 to 24 codes a page.')],
  faq=[('How do I add names?', 'Write the name, a comma, then the link, like “Table 4, https://myshop.com/menu”. Two columns pasted from Excel or Google Sheets work too.'),
       ('Do the codes ever expire?', 'No. Each code holds your link directly, so it works forever and nobody can switch it off.'),
       ('How many can I make?', 'As many as you like. The preview shows the first 60; the zip and the print sheet include all of them.'),
       ('Can I change the colours?', 'Yes. Keep the code dark and the background light, so every phone can read it.'),
       ('Is my list uploaded?', 'No. The codes are made on your device.')]),
 dict(slug='whatsapp-link', apps=['whatsapp', 'instagram'], icon='wa', cat='link', name='WhatsApp link maker',
  short='A wa.me chat link and QR code, with a message ready.',
  title='WhatsApp link generator: wa.me chat link and QR code',
  h1='A link that opens a WhatsApp chat with you.',
  lede='Put it in your bio, on your website or on a printed QR code. One tap and people are chatting with you, with the first message already typed.',
  steps=[('Add your number', 'Pick the country code and type your number.'), ('Write a first message', 'Optional. It appears typed in for them, ready to send.'), ('Share it', 'Copy the link, or download the QR code to print.')],
  faq=[('Do people need to save my number?', 'No. The link opens a chat straight away, without saving the number.'),
       ('Does it work with WhatsApp Business?', 'Yes. The link works the same for normal and Business numbers.'),
       ('Where should I put the link?', 'Your Instagram bio, your Google Business Profile, your website and your email signature. Print the QR code for your counter or menu.'),
       ('Is my number stored anywhere?', 'No. The link is made in your browser.')]),
 dict(slug='qr-code', apps=['whatsapp', 'instagram'], icon='qr', cat='link', name='QR code maker',
  short='QR codes for links and Wi-Fi, in your colours, free forever.',
  title='Free QR code generator: links and Wi-Fi, no sign-up, never expires',
  h1='QR codes that never expire.',
  lede='Make a QR code for a link, a menu or your Wi-Fi, in your colours, with your logo if you like. It works forever, with no sign-up.',
  steps=[('Choose what it opens', 'A link, your Wi-Fi or some text.'), ('Make it yours', 'Colours, round dots, a logo and a few words underneath.'), ('Download and test', 'PNG for screens, SVG for print. Scan it with your phone first.')],
  faq=[('Will this code stop working?', 'No. The link is written straight into the code, so it works for as long as the link does. Some sites make codes that stop working when a trial ends.'),
       ('Can people join my Wi-Fi by scanning?', 'Yes. Choose Wi-Fi, add the name and password, and phones will offer to join.'),
       ('Why won’t my coloured code scan?', 'Phones need dark dots on a light background with strong contrast. The tool warns you when colours are risky.'),
       ('How big should I print it?', 'At least 2 cm wide, bigger if people scan from far away, like a poster across a room.'),
       ('Is anything uploaded?', 'No. The code is made on your device.')]),
 dict(slug='linkedin-carousel', apps=['linkedin'], icon='pdf', cat='img', name='LinkedIn carousel PDF',
  short='Turn slides into the PDF LinkedIn needs for a carousel.',
  title='LinkedIn carousel maker: turn images into a PDF carousel',
  h1='Turn your slides into a LinkedIn carousel.',
  lede='LinkedIn carousels are PDF documents. Drop in your slide images, put them in order, and download one PDF ready to post.',
  steps=[('Add your slides', 'Images made in Canva, Procreate, Figma or anywhere.'), ('Put them in order', 'Drag them around, pick the page shape, add page numbers.'), ('Download the PDF', 'Start a LinkedIn post, choose Add a document, and upload it.')],
  faq=[('Why does LinkedIn need a PDF?', 'Swipeable carousels on LinkedIn are document posts. Each page of the PDF becomes one slide.'),
       ('Which shape is best?', '4:5 tall takes the most room in the feed. 1:1 square is safe too.'),
       ('How many slides can I add?', 'LinkedIn allows up to 300 pages and 100 MB. Most good carousels have 6 to 12.'),
       ('Are my slides uploaded?', 'No. The PDF is made on your device.')]),
 dict(slug='before-after', apps=['instagram', 'linkedin', 'x', 'threads', 'facebook'], icon='ba', cat='img', name='Before and after',
  short='Two photos into one clean before and after post.',
  title='Before and after photo maker for Instagram and LinkedIn',
  h1='Before and after, side by side.',
  lede='Put two photos together with clean labels, stacked, side by side or as two carousel slides. Great for makeovers, redesigns, repairs and results.',
  steps=[('Add both photos', 'The before and the after.'), ('Pick a layout', 'Top and bottom, side by side, or two slides to swipe.'), ('Line them up', 'Drag and zoom each one, then download.')],
  faq=[('Which layout works best?', 'Top and bottom suits wide photos like rooms and websites. Side by side suits tall photos like people. Two slides make people swipe, which can help reach.'),
       ('Can I change the labels?', 'Yes. Write anything, like Day 1 and Day 30, or turn labels off.'),
       ('Are my photos uploaded?', 'No. Everything happens on your device.')]),
 dict(slug='letter-post', apps=['instagram', 'facebook', 'x', 'threads', 'whatsapp'], icon='letter', cat='txt', name='Letter post',
  short='Write a letter, post it as pretty paper slides.',
  title='Letter post maker: turn a letter into an Instagram carousel',
  h1='Post a letter that looks handwritten.',
  lede='Write a letter, a thank-you or an open note, and get it on lined, airmail or kraft paper in handwriting or typewriter letters. Long letters carry on across carousel slides by themselves.',
  steps=[('Write it', 'Who it’s for, your letter, and how you sign off.'), ('Pick the paper', 'Lined, cream, grid, airmail, kraft, blush or night, with tape and a stamp if you like.'), ('Post the slides', 'Download them in order and post them as one carousel.')],
  faq=[('How long can the letter be?', 'As long as you like. When a slide is full, the letter carries on to the next one, and each slide shows 1/3, 2/3 and so on.'),
       ('Can I post it as a story?', 'Yes. Choose 9:16 under Size.'),
       ('Does it look like real handwriting?', 'Handwritten and Neat hand use handwriting fonts, and the lines sit on the paper’s ruled lines like a real letter.'),
       ('Is my letter saved or uploaded?', 'It is saved on this device so you can come back to it. Nothing is uploaded.')]),
 dict(slug='menu-maker', apps=['instagram', 'facebook', 'whatsapp'], icon='menu', cat='img', name='Menu and café posts',
  short='Menu, opening hours and doodle posts that match.',
  title='Free menu maker for Instagram: café and restaurant menu posts',
  h1='A menu post set for your café.',
  lede='Type your menu once and get a matching set of posts: a cover, the menu with prices, a quote, your opening hours and hand-drawn doodle slides, in two colours that look good together.',
  steps=[('Type your menu', 'Headings with ##, then each item, its price and a note.'), ('Pick colours and doodles', 'Coffee, bakery, drinks or food doodles, rounded, hand or serif letters.'), ('Post the set', 'As one carousel, or one a day to fill your grid with matching posts.')],
  faq=[('Can I use it for a bakery, juice bar or restaurant?', 'Yes. Pick the Bakery, Drinks or Food doodles, and type your own headings and items.'),
       ('What if my menu is long?', 'It carries on to a second menu slide by itself.'),
       ('Can I make a story too?', 'Yes. Choose 9:16 under Size for stories, or 1:1 for square posts.'),
       ('Who drew the doodles?', 'They are simple line drawings made for this tool. Use them freely on your posts.'),
       ('Is anything uploaded?', 'No. Everything is made on your device.')]),
 dict(slug='post-to-image', apps=['instagram', 'x', 'threads', 'linkedin'], icon='post', cat='img', name='Post as image',
  short='Turn a text post into a clean image for Instagram.',
  title='Turn a text post into an image for Instagram (X and Threads style)',
  h1='Turn your words into a post image.',
  lede='Write a thought, a tip or a quote and get a clean post card you can share on Instagram, LinkedIn or stories.',
  steps=[('Write your post', 'A tip, a thought or something you already posted.'), ('Add your name', 'Your name, handle and profile photo.'), ('Pick a look', 'Light, dim or dark, a background colour, then download.')],
  faq=[('Is it a screenshot of X?', 'No. It is a clean card in the same spirit, without any app’s logo or verified badge, so it is safe to post anywhere.'),
       ('Can I share someone else’s post?', 'Only with their permission and their name on it. This tool is for your own words.'),
       ('Can I make a carousel?', 'Yes. Put a line with just --- between parts. Each part becomes its own slide, numbered, and you download them all in one zip.'),
       ('Does long text fit?', 'Yes. The text gets smaller as you write more. For long posts, split it into slides with ---.')]),
 dict(slug='watermark', apps=['instagram', 'facebook', 'x', 'threads'], icon='mark', cat='img', name='Watermark photos',
  short='Add your name or logo to many photos at once.',
  title='Add a watermark to photos: your name or logo, many at once',
  h1='Put your name on your photos.',
  lede='Add your handle or logo to one photo or a whole batch, in a corner or across the picture, so your work is always credited.',
  steps=[('Add photos', 'One or a whole batch.'), ('Make your mark', 'Your name, handle or logo. Pick where it goes and how strong.'), ('Download', 'One photo, or all of them in a zip, at full size.')],
  faq=[('Where should a watermark go?', 'A corner is calm and still credits you. Repeat across is best for previews you send clients before they pay.'),
       ('Will it lower the quality?', 'No. Photos are saved at full size, up to 4000 pixels.'),
       ('Are my photos uploaded?', 'No. The mark is added on your device.')]),
 dict(slug='engagement-rate', apps=['instagram', 'tiktok', 'youtube', 'x', 'linkedin', 'facebook'], icon='rate', cat='chk', name='Engagement rate',
  short='Your engagement rate, and whether it is good.',
  title='Engagement rate calculator for Instagram, TikTok and YouTube',
  h1='What is your engagement rate?',
  lede='Add your likes, comments, shares and followers to get your engagement rate, see how it compares, and copy a line for your media kit.',
  steps=[('Pick the app', 'Instagram, TikTok, YouTube, X, LinkedIn or Facebook.'), ('Add your numbers', 'From your last few posts, added up.'), ('Read the result', 'See the band, then copy it for a brand or your media kit.')],
  faq=[('What is a good engagement rate on Instagram?', 'It depends on your size. Accounts with 1K to 10K followers usually get about 2 to 4% per post, 10K to 100K about 1%, and big accounts under 1%. Under 1,000 followers rates of 5 to 20% are normal, because friends like most posts, so brands look at your views instead. The tool compares you only with accounts your size.'),
       ('Why is my engagement rate so high?', 'Small accounts always score high: a few friends liking every post is a big share of 100 followers. It is a real number but not a selling point yet. Views per Reel tell a brand more, so the rate calculator leans on views and ignores engagement under 1,000 followers.'),
       ('What is a good engagement rate on TikTok?', 'Higher than Instagram, because TikTok shows posts to people who don’t follow you. Small accounts often get 6 to 10% by followers; by views, about 4% is typical.'),
       ('Followers or views?', 'Followers is the common way brands ask for it. Views or reach shows how people who actually saw the post reacted, which is fairer for reels and TikTok.'),
       ('Where do I find my numbers?', 'In the app’s insights or analytics, or count them from your last 9 or 10 posts.'),
       ('Is anything saved?', 'No. The numbers stay in this tab.')]),
 dict(slug='youtube-thumbnail', apps=['youtube'], icon='yt', cat='chk', name='Thumbnail preview',
  short='See your thumbnail on the home page, in search and up next.',
  title='YouTube thumbnail preview and checker (size, 2 MB limit)',
  h1='See your thumbnail the way viewers will.',
  lede='Check your thumbnail with your title on the YouTube home page, in search and in the small up next list, in light and dark mode. Compare two thumbnails side by side before you pick one.',
  steps=[('Add your thumbnail', 'The image you plan to upload.'), ('Type the title', 'And the length, so the time badge sits where it will.'), ('Check and save', 'Fix what is flagged, or download a 1280 × 720 copy under 2 MB.')],
  faq=[('What size should a YouTube thumbnail be?', '1280 × 720 pixels (16:9), under 2 MB, as JPG or PNG.'),
       ('Why check the small one?', 'Many people see it tiny, next to another video. If the words can’t be read there, they don’t help.'),
       ('Can I compare two thumbnails?', 'Yes. Add a second one and see A and B side by side in every view, then download the winner.'),
       ('Does the time badge cover anything?', 'Yes, the bottom right corner. Keep faces and words away from it.'),
       ('Is my thumbnail uploaded?', 'No. It is shown from your device.')]),
 dict(slug='youtube-chapters', apps=['youtube'], icon='chap', cat='txt', name='Chapters checker',
  short='Check your timestamps work as YouTube chapters.',
  title='YouTube chapters checker: make timestamps show as chapters',
  h1='Make your timestamps turn into chapters.',
  lede='Paste your timestamps and see straight away if YouTube will turn them into chapters, and why not if it won’t. Then copy a clean version.',
  steps=[('Paste your timestamps', 'Or the whole description. Lines that start with a time are picked up.'), ('Fix what is flagged', 'Each rule is checked: start, count, length and order.'), ('Copy and paste', 'Put the clean list in your video description.')],
  faq=[('Why are my chapters not showing?', 'YouTube needs the first one at 0:00, at least 3 chapters, and each one 10 seconds or longer, in order.'),
       ('Does the format matter?', '0:00 and 00:00 both work. Put the time at the start of the line, then the chapter name.'),
       ('Do chapters help?', 'They help people jump to the part they want, and Google can show them in search results.')]),
 dict(slug='video-vertical', apps=['instagram', 'tiktok', 'youtube'], icon='video', cat='img', name='Video to vertical',
  short='Turn a landscape clip into a 9:16 Reel, Short or TikTok.',
  title='Convert horizontal video to vertical 9:16 for Reels, Shorts and TikTok (free, no watermark)',
  h1='Turn any video into a vertical one.',
  lede='Put a landscape clip from YouTube, a podcast or a camera into a 9:16 frame with a soft blurred background, trim it, and download a video ready for Reels, Shorts and TikTok.',
  steps=[('Add a video', 'A landscape clip from your camera, a podcast or a YouTube video of yours.'), ('Frame it', 'Blurred background, zoom in, or a colour. Drag to move it, and trim the start and end.'), ('Download', 'An MP4 at 1080 × 1920, with sound and no watermark.')],
  faq=[('Is there a watermark?', 'No. The video is made on your device and is yours.'),
       ('How long does it take?', 'About as long as the part you keep. A 30-second clip takes about 30 seconds. Keep the tab open while it works.'),
       ('Which is better, blurred or zoomed in?', 'Zoom in when one person is talking, so they fill the screen. Blurred background when you need the whole picture, like a screen recording or a group.'),
       ('Will it be MP4?', 'In Chrome, Edge and Safari, yes. Some browsers can only make WebM, and the tool tells you when that happens.'),
       ('Is my video uploaded?', 'No. It never leaves your device.')]),
 dict(slug='reel-cover', apps=['instagram', 'tiktok'], icon='cover', cat='img', name='Reel cover maker',
  short='Pick your best frame, add a title, check it on your grid.',
  title='Reel cover maker: pick a frame, add a title, see it on your Instagram grid',
  h1='Covers that make your grid look planned.',
  lede='Pick the best frame from your reel, add a bold title, and see exactly how it will look on your profile grid before you post.',
  steps=[('Add your reel', 'Or any photo. Slide to pick the best frame.'), ('Add a title', 'A few words that say what the reel is about. Keep them inside the yellow lines.'), ('Use it as the cover', 'When you post, tap Edit cover, then Add from camera roll.')],
  faq=[('Why do covers matter?', 'People decide what to watch from your grid. A clear title on each cover tells new visitors what your page is about.'),
       ('Why are there yellow lines?', 'Your profile grid shows only the middle 3:4 of a 9:16 cover. Anything outside the lines is cut off there.'),
       ('Does it work for TikTok?', 'Yes. TikTok covers are 9:16 too. Keep the title in the middle, because TikTok puts the view count at the bottom.'),
       ('Is my video uploaded?', 'No. The frame is taken on your device.')]),
 dict(slug='rate-calculator', apps=['instagram', 'tiktok', 'youtube'], icon='money', cat='chk', name='Brand deal rate calculator',
  short='What to charge for a Reel, TikTok or YouTube mention.',
  title='Influencer rate calculator: what to charge for a Reel, TikTok or YouTube video',
  h1='What should you charge a brand?',
  lede='Add your followers, views and engagement and get a fair starting price for a Reel, post, stories, TikTok or YouTube video, with usage rights and exclusivity counted in.',
  steps=[('Pick the app and format', 'Reel, post, stories, TikTok, a YouTube mention or a whole video.'), ('Add your numbers', 'Followers, your average views and your engagement rate.'), ('Add the extras', 'Ads, reposts and exclusivity cost brands more. Then copy the price for your rate card.')],
  faq=[('How is the price worked out?', 'From what creators your size were paid in 2025 rate cards, for India and for the US and UK. Your real views and engagement move it up or down a little, and usage rights and exclusivity add to it.'),
       ('How much do Indian creators charge for a Reel?', 'In 2025 rate cards, 1K to 10K followers usually got ₹1,500 to ₹6,000 a Reel, and 10K to 100K followers ₹6,000 to ₹35,000. Your niche and engagement can move this a lot.'),
       ('Why does my audience’s country matter?', 'Brands pay different amounts in different markets. Budgets in India are usually lower than in the US or UK, so the tool adjusts for that.'),
       ('Should I quote the low or high number?', 'Start near the top of the range. It is easier to come down than to go up.'),
       ('Is this an official rate?', 'No. There is no official rate. It is a fair, explainable starting point to negotiate from.')]),
 dict(slug='proposal-maker', apps=['instagram', 'youtube', 'tiktok', 'linkedin', 'whatsapp'], icon='prop', cat='chk', name='Proposal maker',
  short='Clean PDF proposals and quotes for brands and clients.',
  title='Free proposal maker: clean PDF proposals for brand deals and clients',
  h1='Send a proposal that looks the part.',
  lede='Make a brand deal pitch, a client proposal or a quote with big margins, rounded cards and a price table that adds itself up. Download a PDF with clickable links, or the pages as images.',
  steps=[('Start from a template', 'Brand deal, client project or quote. Every word can be changed.'), ('Make it yours', 'Add sections like packages, numbers, a timeline or a photo, and pick a look.'), ('Download the PDF', 'Send it by email or WhatsApp. Your email, phone and links stay clickable.')],
  faq=[('What should a brand deal proposal include?', 'Why you fit the brand, your numbers, exactly what you will post, two or three priced packages, dates, usage rights and one clear next step. The brand deal template has all of these.'),
       ('Does the price table add up by itself?', 'Yes. Type each price and the total appears, in rupees, dollars, euros or pounds.'),
       ('Can people click the links in the PDF?', 'Yes. Emails, phone numbers, websites and @handles in the Next step section stay clickable.'),
       ('Is there a watermark?', 'No. The PDF is yours, with nothing added.'),
       ('Is my proposal saved?', 'Yes, on this device only, so you can come back to it. Nothing is uploaded.')]),
 dict(slug='media-kit', apps=['instagram', 'youtube', 'tiktok', 'linkedin', 'x'], icon='kit', cat='chk', name='Media kit maker',
  short='A one-page PDF of your numbers to send to brands.',
  title='Free media kit maker for creators: one-page PDF for brand deals',
  h1='A media kit brands actually read.',
  lede='Fill in your numbers, audience and past work and get a clean one-page PDF to send to brands. Your details are saved in your browser, so updating it next month takes a minute.',
  steps=[('Fill in your details', 'Who you are, your numbers on each app, your audience and the brands you’ve worked with.'), ('Pick a colour', 'The page updates as you type.'), ('Send it', 'Download the PDF and attach it to your pitch emails.')],
  faq=[('What should a media kit include?', 'Who you are, your numbers on each app, who your audience is, brands you’ve worked with, what you offer and how to reach you. One page is enough.'),
       ('Should I put my prices in it?', 'Many creators send prices separately, after a brand shows interest. You can turn prices off and keep the list of what you offer.'),
       ('How often should I update it?', 'Every month or two, or after a big jump in followers. Your details stay saved in this browser.'),
       ('Is my information uploaded?', 'No. It is saved only in this browser on this device.')]),

 dict(slug='giveaway-picker', apps=['instagram', 'youtube', 'tiktok', 'x', 'threads', 'facebook'], icon='gift', cat='chk', name='Giveaway picker',
  short='Pick fair, random giveaway winners from comments.',
  title='Instagram giveaway picker: random comment winner, free, no limits',
  h1='Pick a giveaway winner, fairly.',
  lede='Paste the comments, set your rules, and draw winners and backups at random. No login, no 200-comment limit, and a winner post ready to share.',
  steps=[('Paste the entries', 'Copy the comments from Instagram, YouTube or TikTok on a computer, or paste names from a sheet.'), ('Set your rules', 'One entry per person, a number of friends they must tag, and anyone to leave out.'), ('Draw', 'Pick winners and backups, then download a winner post for your story.')],
  faq=[('Is the draw really random?', 'Yes. Every winner is picked with your browser’s secure random numbers (crypto.getRandomValues), so every entry has the same chance.'),
       ('How do I get the comments?', 'Open the post on a computer, scroll until every comment has loaded, select them and copy. Paste everything here: each line counts as one entry, and the first @name on a line is the person.'),
       ('Can it check that people tagged friends?', 'Yes. Set “Must tag friends” and lines with fewer @mentions than that are left out.'),
       ('Is there a limit on comments?', 'No. It is free, with no limit, and nothing is sent anywhere.'),
       ('Does it check follows or likes?', 'No. Apps don’t let other sites see that. Check those by hand for the winner before you announce them; that’s what backups are for.')]),
 dict(slug='youtube-thumbnail-download', apps=['youtube'], icon='ytdl', cat='img', name='YouTube thumbnail downloader',
  short='Save any video’s thumbnail in HD, or make a mood board.',
  title='YouTube thumbnail downloader: save thumbnails in HD (1280×720), free',
  h1='Download any YouTube thumbnail in HD.',
  lede='Paste a video or Shorts link to save its thumbnail in every size. Paste many links to see them side by side and study what gets clicks.',
  steps=[('Paste a link', 'From the Share button on any video or Short.'), ('Pick a size', 'HD 1280 × 720 when the video has it, then smaller sizes.'), ('Save or compare', 'Download one, or paste many links for a mood board and a zip.')],
  faq=[('Can I use other people’s thumbnails?', 'They belong to the people who made them. Use them to study what works and for your own research, not to post as yours.'),
       ('Why is there no HD size for some videos?', 'Older or small videos sometimes have no 1280 × 720 version. The tool then picks the biggest one there is.'),
       ('Does it work with Shorts?', 'Yes, and with live streams and youtu.be links.'),
       ('Is it free?', 'Yes, with no sign-up.')]),
 dict(slug='video-frame', apps=['youtube', 'instagram', 'tiktok'], icon='frame', cat='img', name='Video frame grabber',
  short='Save sharp, full-size stills from any video.',
  title='Extract frames from video: save a still image from MP4 or MOV, free',
  h1='Grab sharp stills from your video.',
  lede='Step through your video frame by frame and save any moment at full size, or let it find the sharpest frames for you. For covers, thumbnails and carousels.',
  steps=[('Add a video', 'MP4, MOV or WebM from your phone or camera.'), ('Find the moment', 'Scrub, step one frame at a time, or tap “Find the sharpest frames”.'), ('Download', 'As JPG or PNG, one still or a zip of all of them.')],
  faq=[('Is it full quality?', 'Yes. Each still is the frame at the video’s own size, like 1920 × 1080 or 3840 × 2160.'),
       ('How does it pick the sharpest frames?', 'It checks 40 moments, scores how crisp the edges are, skips dark and blurry ones, and keeps the 6 sharpest that aren’t too close together.'),
       ('Is my video uploaded?', 'No. It stays on your device.')]),
 dict(slug='meme-maker', apps=['instagram', 'x', 'threads', 'whatsapp', 'facebook'], icon='meme', cat='img', name='Meme maker',
  short='Classic, caption, two-photo and poster memes.',
  title='Meme maker: make a meme from your photo, free, no watermark',
  h1='Make a meme from any photo.',
  lede='The classic top and bottom text, a caption above, two photos for this-vs-that, or a poster. Sized for posts and stories, with no watermark.',
  steps=[('Add a photo', 'Or two, for a before and after.'), ('Write it', 'The text fits itself. Change the size, colour and caps.'), ('Download', 'As it is, square, 4:5 for the feed or 9:16 for stories.')],
  faq=[('Is there a watermark?', 'No.'), ('Which font is the classic one?', 'Anton, a free font that looks like the classic meme letters and works on every phone.'),
       ('Can I use any photo?', 'Use your own photos, or ones you have the right to use.')]),
 dict(slug='video-compress', apps=['whatsapp', 'instagram', 'youtube', 'tiktok', 'linkedin', 'x', 'facebook'], icon='vshrink', cat='img', name='Shrink a video',
  short='Make a video small enough for WhatsApp or email.',
  title='Compress video free: shrink to 16 MB for WhatsApp or 25 MB for email, no upload',
  h1='Make any video small enough to send.',
  lede='Pick the size you need, like 16 MB for WhatsApp or 25 MB for email, and get a smaller MP4 that still looks good. Trim it and make the picture smaller in the same step.',
  steps=[('Add a video', 'From your phone, camera or a screen recording.'), ('Pick a size', '16 MB, 25 MB, 50 MB, any size you type, or just the best look.'), ('Shrink and download', 'It plays through once while it shrinks, then saves an MP4.')],
  faq=[('How does it hit the size?', 'It works out the bitrate from the size and length you want: megabytes × 8 ÷ seconds, minus room for the sound. Shorter clips and smaller pictures look better at the same size.'),
       ('How long does it take?', 'As long as the part you keep. A 1-minute video takes about a minute. Keep the tab open.'),
       ('Will it be MP4?', 'In Chrome, Edge and Safari, yes. Some browsers can only make WebM, and the tool says so.'),
       ('Is my video uploaded?', 'No. It is shrunk on your device.')]),
 dict(slug='content-calendar', apps=['instagram', 'tiktok', 'youtube', 'linkedin', 'x', 'threads', 'facebook'], icon='cal', cat='chk', name='Post planner',
  short='Plan the week’s posts, drag them between days.',
  title='Free content calendar and post planner for Instagram, TikTok and YouTube',
  h1='Plan your week of posts in one place.',
  lede='A simple weekly planner for creators: add post ideas, drag them onto days, track what is drafted and posted, and add the week to your phone calendar with reminders.',
  steps=[('Add your ideas', 'A title, the app, the format and a caption if you have one.'), ('Drag them onto days', 'Set a time and a status: idea, drafted, ready or posted.'), ('Get reminders', 'Add the week to your phone calendar, with a reminder 15 minutes before each post.')],
  faq=[('Where are my posts saved?', 'In this browser, on this device. Nothing is uploaded, so there is no account. Download the spreadsheet to keep a copy.'),
       ('Can it post for me?', 'No. It plans and reminds you. Posting yourself also lets you use trending sounds and reply to early comments.'),
       ('How do reminders work?', 'Tap “Add this week to my calendar”. Open the file and your phone or computer calendar adds each post with a reminder.'),
       ('Can I use it on my phone?', 'Yes. Tap a post to change its day, time or status.')]),
 dict(slug='auto-captions', apps=['instagram', 'tiktok', 'youtube', 'linkedin', 'facebook'], icon='cc', cat='img', name='Auto captions',
  short='Word-by-word captions on your reel, made on your device.',
  title='Auto captions for Reels, TikTok and Shorts: free, word by word, no watermark',
  h1='Add captions that light up word by word.',
  lede='Drop in a reel where you talk. It writes the captions for you, in English, Hindi, Telugu, Tamil and more, lets you fix any word, and burns them into your video in a bold style. Or download an .srt file.',
  steps=[('Add your video', 'A reel, TikTok or Short where you speak.'), ('Make captions', 'Pick the language, or let it find it. Fix any word in the list.'), ('Style and download', 'Pick a style, the spoken-word colour and where they sit, then download the video or an .srt.')],
  faq=[('Is it free with no watermark?', 'Yes. The captions are made on your device with an open speech model, so there is nothing to pay for and nothing added to your video.'),
       ('Which languages work?', 'Most of them, including English, Hindi, Telugu, Tamil, Kannada, Malayalam, Marathi and Bengali. Pick “Better” for anything but clear English.'),
       ('Why does it download something?', 'The speech model (Whisper, by OpenAI, MIT licence) runs in your browser. It downloads once, 40 or 80 MB, and your browser keeps it.'),
       ('Can I fix wrong words?', 'Yes. Every caption line is listed under the video. Type over any word and the preview updates.'),
       ('What is an .srt file?', 'A plain captions file. YouTube, LinkedIn and Facebook let you upload it so viewers can turn captions on and off.'),
       ('Is my video uploaded?', 'No. It never leaves your device.')]),
 dict(slug='banner-maker', apps=['youtube', 'linkedin', 'x', 'facebook'], icon='banner', cat='img', name='Profile banner maker',
  short='YouTube, LinkedIn, X and Facebook banners at the right size.',
  title='YouTube banner, LinkedIn banner and X header maker: free, right size, safe areas shown',
  h1='One banner, right for every app.',
  lede='Make your YouTube channel art, LinkedIn banner, X header and Facebook cover at the exact size, with the safe area and your profile photo shown, so nothing important gets cut off.',
  steps=[('Write your lines', 'Your name, what you make, and a small corner line like upload days.'), ('Pick a background', 'A colour, a gradient, a pattern or your own photo.'), ('Download', 'One banner, or all four sizes at once.')],
  faq=[('What size is a YouTube banner?', '2560 × 1440 pixels. Only the middle 1546 × 423 shows on every device, so keep words and logos there.'),
       ('What size is a LinkedIn banner?', '1584 × 396 pixels. Your profile photo covers the lower left on a computer.'),
       ('What size is an X header?', '1500 × 500 pixels. Your photo covers the lower left, and phones cut a little from the top and bottom.'),
       ('What size is a Facebook cover?', 'It shows at 820 × 312 on computers and 640 × 360 on phones. The tool makes it at twice the size, 1640 × 624, so it stays sharp.'),
       ('Is my photo uploaded?', 'No. Everything is made on your device.')]),
 dict(slug='collage-maker', apps=['instagram', 'facebook', 'whatsapp', 'x', 'threads'], icon='collage', cat='img', name='Photo collage maker',
  short='2 to 9 photos in one post, with neat gaps.',
  title='Photo collage maker for Instagram: free, 4:5 and story size, no watermark',
  h1='Put several photos in one post.',
  lede='Drop in 2 to 9 photos, pick a layout, and set the gaps, corners and background. Drag each photo to frame it, then download one sharp image at Instagram size.',
  steps=[('Add your photos', 'Between 2 and 9. Layouts change with the number.'), ('Pick a layout', 'Set the gap, corners, background and size.'), ('Frame and download', 'Tap a photo to drag or zoom it, then download.')],
  faq=[('What size is it?', '1080 × 1350 (4:5) for posts by default, or 1:1, 9:16 for stories, or 16:9.'),
       ('Is there a watermark?', 'No.'),
       ('Can I change the order?', 'Yes. Tap a photo, then use the arrows on it to swap it with the one next to it.'),
       ('Are my photos uploaded?', 'No. The collage is made on your device.')]),
]
ORDER = ['carousel-designer', 'letter-post', 'menu-maker', 'auto-captions', 'video-vertical', 'video-compress', 'reel-cover', 'fit-to-instagram', 'collage-maker', 'meme-maker', 'video-frame', 'carousel-splitter', 'resize-all', 'compress-image', 'heic-to-jpg', 'photos-to-pdf', 'grid-maker', 'feed-preview',
         'youtube-thumbnail', 'youtube-thumbnail-download', 'banner-maker', 'youtube-chapters', 'post-to-image', 'thread-splitter', 'linkedin-carousel', 'before-after', 'watermark',
         'rate-calculator', 'proposal-maker', 'media-kit', 'engagement-rate', 'safe-zones', 'ai-label-checker', 'character-counter', 'qr-code', 'bulk-qr-code', 'whatsapp-link', 'follow-buttons', 'giveaway-picker', 'content-calendar']
TOOLS.sort(key=lambda t: ORDER.index(t['slug']))

# X and Threads are the same kind of app (short text posts), so they share one page.
APPS['x'] = ('X & Threads', APPS['x'][1],
   'Split long text into threads, turn posts into images, and get sizes and character limits right for X and Threads.',
   [('X post', '280 characters'), ('Threads post', '500 characters'), ('Links on X', 'count as 23 characters'), ('X image', '1600 × 900 (16:9)'), ('X header', '1500 × 500'), ('Threads carousel', 'up to 20 photos')])
SOLO = {'threads': 'Threads'}  # apps shown inside another app's page, by name
for t in TOOLS:
    t['works'] = [a for a in t['apps']]  # every app it works for, shown as chips
    t['apps'] = list(dict.fromkeys('x' if a == 'threads' else a for a in t['apps']))
del APPS['threads']
# Every app gets a page. Tools made for that app come first, then common tools that also work there.
PAGES = [a for a in APPS if a not in ('whatsapp', 'facebook')]  # not where creators publish, so no page of their own
MADE = {'letter-post': ['instagram'], 'menu-maker': ['instagram'], 'youtube-thumbnail-download': ['youtube'], 'carousel-designer': ['instagram'], 'banner-maker': ['youtube', 'linkedin', 'x'], 'collage-maker': ['instagram'], 'auto-captions': ['instagram', 'tiktok', 'youtube'], 'fit-to-instagram': ['instagram'], 'carousel-splitter': ['instagram'], 'grid-maker': ['instagram'], 'feed-preview': ['instagram'],
        'ai-label-checker': ['instagram'], 'safe-zones': ['instagram', 'tiktok', 'youtube'], 'reel-cover': ['instagram', 'tiktok'],
        'video-vertical': ['instagram', 'tiktok', 'youtube'], 'linkedin-carousel': ['linkedin'], 'thread-splitter': ['x'], 'post-to-image': ['x'],
        'youtube-thumbnail': ['youtube'], 'youtube-chapters': ['youtube']}
for t in TOOLS: t['made'] = MADE.get(t['slug'], [])
def home(t): return (t['made'] or [a for a in t['apps'] if a in PAGES] or PAGES)[0]


PLANNED = [
]

e = html.escape
def svg(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg>'
BRAND = {'instagram': 'linear-gradient(45deg,#feda75,#fa7e1e 25%,#d62976 55%,#962fbf 80%,#4f5bd5)', 'youtube': '#ff0033', 'linkedin': '#0a66c2',
         'x': '#000', 'tiktok': '#000', 'whatsapp': '#25d366', 'facebook': '#1877f2', 'threads': '#000'}
def bsvg(a): return f'<span class="bi b-{a}" style="background:{BRAND[a]}">{asvg(a)}</span>'
def asvg(a): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{APPS[a][1]}</svg>'
def for_app(a): return [t for t in TOOLS if a in t['apps']]
def card(t, pre=''):
    return f'<li><a href="{pre}{t["slug"]}/"><span class="i {CATS[t["cat"]][1]}">{svg(t["icon"])}</span><b>{e(t["name"])}</b><span>{e(t["short"])}</span></a></li>'
def app_tiles(pre, cur=None):
    return ''.join(f'<li><a href="{pre}{a}/"{" aria-current=page" if a == cur else ""}>{bsvg(a)}<b>{e(n)}</b><small>{len(for_app(a))} tools</small></a></li>' for a, (n, *_ ) in APPS.items() if a in PAGES)
def menu(kit):
    links = ''.join(f'<a href="{kit}{a}/">{bsvg(a)}{e(n)}</a>' for a, (n, *_ ) in APPS.items() if a in PAGES)
    return f'<details class="bymenu"><summary class="pill">By app<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary><div class="menu">{links}<a class="all" href="{kit}">All tools</a></div></details>'

HEAD = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f1f1ef">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kazama Kit">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="{up}assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="{kit}kit.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{kit}"><img src="{up}assets/logo.svg" alt="" width="26" height="26">Kazama Kit <small>free tools for people who post</small></a>
  <nav>{nav}<a class="pill dark" href="{up}">Need a website?</a></nav>
</div></header>
'''
FOOT = '''<footer class="foot"><div class="wrap">
  <div class="made"><img src="{up}assets/gubbi-laptop.svg" alt="" width="40" height="40"><span>Made by <a href="{up}">Kazama Studio</a>, a tiny studio that makes small websites and hand-drawn art.</span></div>
  <span>Free, no sign-up. Your files stay on your device.</span>
</div></footer>
<script>document.addEventListener('click',e=>{{document.querySelectorAll('.bymenu[open]').forEach(d=>{{if(!d.contains(e.target))d.open=false}})}});document.addEventListener('keydown',e=>{{if(e.key==='Escape')document.querySelectorAll('.bymenu[open]').forEach(d=>d.open=false)}});</script>
'''
LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'
def short_desc(s, n=158):
    s = ' '.join(s.split())
    if len(s) <= n: return s
    cut = s[:n].rsplit(' ', 1)[0].rstrip(',;:')
    return cut + '…'
def crumbs(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}
SHARE = []
MODS = {}
def write(path, out):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    old = open(path, encoding='utf8').read() if os.path.exists(path) else None
    if old != out: MODS[rel] = datetime.date.today().isoformat()
    open(path, 'w', encoding='utf8', newline='\n').write(out)

def tool_page(t):
    src = open(os.path.join(ROOT, '_src', t['slug'] + '.html'), encoding='utf8').read()
    url = f'{SITE}/tools/{t["slug"]}/'
    desc = short_desc(t['lede'].replace('“', '"').replace('”', '"'))
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', 'name': t['name'], 'url': url, 'description': desc, 'applicationCategory': 'MultimediaApplication',
         'operatingSystem': 'Any', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
         'publisher': {'@type': 'Organization', 'name': 'Kazama Studio', 'url': SITE + '/'}},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]},
        crumbs([('Kazama Kit', SITE + '/tools/'), (APPS[home(t)][0] + ' tools', f'{SITE}/tools/{home(t)}/'), (t['name'], url)])]}, ensure_ascii=False)
    # more tools: others for the same apps first, then the rest
    others = [o for o in TOOLS if o['slug'] != t['slug']]
    others.sort(key=lambda o: -len(set(o['apps']) & set(t['apps'])))
    more = others[:3]
    def chip(a):
        if a in PAGES: return f'<a href="../{a}/">{bsvg(a)}{e(APPS[a][0])}</a>'
        k = 'x' if a in SOLO else a
        return f'<span>{bsvg(k)}{e(SOLO.get(a) or APPS[a][0].split(" &")[0])}</span>'
    chips = ''.join(chip(a) for a in dict.fromkeys('x' if a == 'threads' and 'x' in t['apps'] else a for a in t['works']))
    SHARE.append({'file': f"{t['slug']}/share.jpg", 'kick': APPS[home(t)][0] + ' tool', 'title': t['h1'], 'sub': t['short'], 'icon': ICONS[t['icon']], 'cat': t['cat']})
    out = HEAD.format(title=e(t['title']) + ' · Kazama Kit', desc=e(desc), url=url, site=SITE, up='../../', kit='../', ld=ld,
                      img=f'{SITE}/tools/{t["slug"]}/share.jpg', alt=e(t['name'] + ' – free, runs on your device'),
                      nav=menu('../') + '<a class="pill hide-s" href="../">All tools</a>')
    out += f'''<main class="wrap">
<section class="hero tool">
  <p class="crumb"><a href="../">All tools</a> / <a href="../{home(t)}/">{e(APPS[home(t)][0])}</a></p>
  <h1>{e(t["h1"])}</h1>
  <p>{e(t["lede"])}</p>
  <div class="works"><span>Works for</span>{chips}</div>
  <span class="safe">{LOCK}Runs on your device. Nothing is uploaded.</span>
</section>
{src.strip()}
<section class="sec"><h2>How it works</h2><ol class="steps">{"".join(f"<li><b>{e(a)}</b><p>{e(b)}</p></li>" for a, b in t["steps"])}</ol></section>
<section class="sec"><h2>Questions</h2><div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])}</div></section>
<section class="sec"><h2>More tools</h2><ul class="cards">{"".join(card(o, "../") for o in more)}</ul></section>
</main>
'''
    out += FOOT.format(up='../../') + '</body>\n</html>\n'
    write(os.path.join(ROOT, t['slug'], 'index.html'), out)

def app_page(a):
    name, _, intro, facts = APPS[a]
    url = f'{SITE}/tools/{a}/'
    ts = for_app(a)
    mine = [t for t in ts if a in t['made']]
    rest = [t for t in ts if a not in t['made']]
    title = f'Free {name} tools for creators and small businesses'
    desc = f'Free {name} tools: {intro[0].lower() + intro[1:]} No sign-up, nothing uploaded.'
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': title, 'url': url, 'description': desc,
         'hasPart': [{'@type': 'WebApplication', 'name': t['name'], 'url': f'{SITE}/tools/{t["slug"]}/'} for t in ts]},
        crumbs([('Kazama Kit', SITE + '/tools/'), (name + ' tools', url)])]}, ensure_ascii=False)
    SHARE.append({'file': f'{a}/share.jpg', 'kick': 'Kazama Kit', 'title': f'Free {name} tools', 'sub': f'{len(for_app(a))} tools that run on your device. No sign-up.', 'app': a, 'icon': APPS[a][1], 'brand': BRAND[a]})
    out = HEAD.format(title=e(title) + ' · Kazama Kit', desc=e(short_desc(desc)), url=url, site=SITE, up='../../', kit='../', ld=ld,
                      img=f'{SITE}/tools/{a}/share.jpg', alt=e(f'Free {name} tools from Kazama Kit'),
                      nav=menu('../') + '<a class="pill hide-s" href="../">All tools</a>')
    out += f'''<main class="wrap">
<section class="hero tool">
  <p class="crumb"><a href="../">All tools</a> / {e(name)}</p>
  <h1>Free {e(name)} tools.</h1>
  <p>{e(intro)}</p>
  <span class="safe">{LOCK}Free, no sign-up, nothing uploaded.</span>
</section>
<nav class="approw" aria-label="Pick an app"><ul style="--n:{len(PAGES)}">{app_tiles("../", a)}</ul></nav>
<section class="sec first"><h2>Made for {e(name)}</h2><ul class="cards">{"".join(card(t, "../") for t in mine)}</ul></section>
<section class="sec"><h2>Also works for {e(name)}</h2><p class="note sub2">Everyday tools that work on every app, set up with {e(name)} sizes.</p><ul class="cards">{"".join(card(t, "../") for t in rest)}</ul></section>
<section class="sec"><h2>{e(name)} sizes and limits</h2><dl class="facts">{"".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)}</dl>
<p class="note" style="margin-top:12px">Apps change these now and then. We check them when we update the tools.</p></section>
</main>
'''
    out += FOOT.format(up='../../') + '</body>\n</html>\n'
    write(os.path.join(ROOT, a, 'index.html'), out)

def hub():
    url = SITE + '/tools/'
    desc = ('Free tools for creators: auto captions, carousel designer, collage maker, video to vertical, QR codes, '
            'banners and more for Instagram, YouTube and TikTok. No sign-up, nothing uploaded.')
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Kazama Kit', 'url': url, 'description': desc,
        'publisher': {'@type': 'Organization', 'name': 'Kazama Studio', 'url': SITE + '/'},
        'hasPart': [{'@type': 'WebApplication', 'name': t['name'], 'url': f'{url}{t["slug"]}/'} for t in TOOLS]}, ensure_ascii=False)
    chips = ''.join(f'<button type="button" data-v="{k}">{n}</button>' for k, (n, _) in CATS.items())
    def key(t): return e((t['name'] + ' ' + t['short'] + ' ' + t['title'] + ' ' + ' '.join(APPS[a][0] for a in t['apps'])).lower())
    items = ''.join(card(t).replace('<li>', f'<li data-c="{t["cat"]}" data-k="{key(t)}">', 1) for t in TOOLS)
    # what people search for most among free creator tools (see REVIEW.md), shown first
    POP = [('carousel-designer', 'Most used'), ('auto-captions', 'New'), ('giveaway-picker', 'New'), ('youtube-thumbnail-download', 'New'), ('qr-code', 'Most used'), ('collage-maker', '')]
    byslug = {t['slug']: t for t in TOOLS}
    popular = ''.join(f'<li><a href="{s}/"><span class="i {CATS[byslug[s]["cat"]][1]}">{svg(byslug[s]["icon"])}</span><span class="pt">{f"<em>{tag}</em>" if tag else ""}<b>{e(byslug[s]["name"])}</b><span>{e(byslug[s]["short"])}</span></span></a></li>' for s, tag in POP if s in byslug)
    SHARE.append({'file': 'share.jpg', 'kick': 'Kazama Kit', 'title': 'Free tools for people who post', 'sub': f'{len(TOOLS)} tools for Instagram, YouTube, TikTok and more. Nothing uploaded.', 'icon': ICONS['deck'], 'cat': 'img'})
    out = HEAD.format(title='Kazama Kit: free tools for creators on Instagram, YouTube, TikTok and LinkedIn', desc=e(desc), url=url, site=SITE, up='../', kit='./', ld=ld,
                      img=f'{SITE}/tools/share.jpg', alt='Kazama Kit: free tools for creators',
                      nav=menu('./'))
    out += f'''<main class="wrap">
<section class="hero hub">
  <h1>Small tools for people who post.</h1>
  <p>Turn videos vertical, make covers, split carousels and price brand deals, right in your browser. Free, no sign-up, and your files never leave your phone or laptop.</p>
  <p class="mtag">Free, no sign-up. Your files stay on your phone.</p>
  <div class="find">
    <label class="sr" for="q">Find a tool</label><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
    <input id="q" type="text" placeholder="Search: resize, QR, WhatsApp…" autocomplete="off">
  </div>
</section>
<nav class="approw" aria-label="Tools by app"><h2 class="lab">Pick your app</h2><ul style="--n:{len(PAGES)}">{app_tiles("")}</ul></nav>
<section class="sec pop" aria-labelledby="poph"><h2 id="poph" class="lab">Popular right now</h2><ul class="popl">{popular}</ul></section>
<section id="all" class="sec first"><div class="allhead"><h2>All tools</h2><div class="seg" id="cat" data-v="all"><button type="button" data-v="all">All</button>{chips}</div></div>
<ul class="cards" id="list">{items}</ul>
<p class="note" id="none" hidden>Nothing matches that yet. <a href="../#hello">Tell me what you need</a> and I might build it.</p></section>
<section class="sec why"><h2>Why these tools</h2><ul class="cards plain">
  <li><div><b>Free, no sign-up</b><span>Open a tool and use it. No account, no trial, no watermark.</span></div></li>
  <li><div><b>Your files stay with you</b><span>Everything runs inside your browser. Nothing is uploaded to a server.</span></div></li>
  <li><div><b>Made for posting</b><span>Sizes, limits and crops for each app, kept up to date.</span></div></li>
</ul></section>
{f'<section class="sec"><h2>Coming next</h2><ul class="soon">{"".join(f"<li><b>{e(n)}</b> {e(d)}</li>" for _, n, d in PLANNED)}</ul></section>' if PLANNED else ''}
</main>
<style>
.hub{{padding-top:8px}}.hub h1{{font-size:clamp(38px,5.4vw,68px);max-width:none}}.hub p{{margin-top:10px}}
.find{{margin-top:20px;max-width:720px}}
.find input{{min-height:58px;border-radius:99px;padding:0 24px;background:var(--card);font-size:17px;box-shadow:0 1px 2px #0000000d}}
.allhead{{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;margin-bottom:16px}}.allhead h2{{margin:0}}
.allhead .seg{{background:var(--card)}}.allhead .seg [aria-pressed=true]{{background:var(--ink);color:#fff;box-shadow:none}}
.sec.pop{{padding-top:26px;margin-top:0}}.pop h2.lab{{display:block;margin:0 0 10px;font-size:14px;font-weight:600;letter-spacing:0;color:var(--mut)}}
.popl .i{{width:44px;height:44px;border-radius:13px;display:grid;place-items:center}}.popl .i svg{{width:23px;height:23px;fill:none;stroke:var(--ink);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.popl{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}}
.popl li{{display:flex}}.popl a{{flex:1;position:relative;display:flex;gap:12px;align-items:center;padding:14px;border-radius:18px;background:var(--card);text-decoration:none;color:inherit;box-shadow:0 1px 2px #0000000d;transition:transform .15s,box-shadow .15s}}
.popl a:hover{{transform:translateY(-2px);box-shadow:0 8px 24px #0000001a}}
.popl .i{{flex:none}}.popl .pt{{display:grid;gap:2px;min-width:0}}.popl b{{font-size:15.5px}}.popl .pt span{{font-size:13px;color:var(--mut);line-height:1.35}}
.popl em{{justify-self:start;font-style:normal;font-size:10.5px;font-weight:700;padding:1px 7px;border-radius:99px;background:var(--ink);color:#fff;margin-bottom:2px;letter-spacing:.02em}}
@media(max-width:900px){{.popl{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-inline:16px;margin:0 -16px;padding:2px 16px 8px;scrollbar-width:none}}.popl li{{flex:0 0 78%;scroll-snap-align:start}}.popl::-webkit-scrollbar{{display:none}}}}
.cards.plain div{{display:grid;gap:6px;height:100%;padding:22px;border-radius:var(--r);background:var(--card)}}
.soon{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px;max-width:960px}}
.soon li{{padding:12px 0;border-bottom:1px solid var(--line);color:var(--mut);font-size:15px}}
.soon b{{color:var(--ink);margin-right:6px}}
@media(max-width:700px){{.soon{{grid-template-columns:minmax(0,1fr)}}}}
@media(min-width:641px){{
 .hub{{display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,440px);gap:8px 40px;align-items:end;padding:10px 0 22px}}
 .hub h1{{font-size:clamp(34px,3.7vw,50px);grid-column:1}}.hub p:not(.mtag){{grid-column:1;font-size:17px;margin-top:6px;max-width:44em}}
 .hub .find{{grid-column:2;grid-row:1/3;margin:0;max-width:none}}.hub .find input{{min-height:52px}}
 #all.sec.first{{padding-top:26px}}.allhead{{margin-bottom:12px}}.allhead h2{{font-size:clamp(26px,2.6vw,34px)}}
}}
@media(min-width:641px) and (max-width:900px){{.hub{{grid-template-columns:minmax(0,1fr)}}.hub .find{{grid-column:1;grid-row:auto;margin-top:12px}}}}
.find{{position:relative}}.find svg{{position:absolute;left:22px;top:50%;translate:0 -50%;width:20px;height:20px;fill:none;stroke:var(--mut);stroke-width:2.2;stroke-linecap:round;pointer-events:none}}
.find input{{padding-left:52px}}.mtag{{display:none}}
@media(max-width:640px){{
 .hub{{padding:16px 0 18px}}.hub h1{{font-size:31px}}.hub p{{display:none}}.hub .mtag{{display:block;font-size:14px;margin-top:6px}}
 .find{{margin-top:16px}}.find input{{min-height:46px;border-radius:14px;font-size:16px;padding-left:42px;box-shadow:none}}.find svg{{left:14px;width:18px;height:18px}}
 .allhead{{display:block;margin-bottom:10px}}.allhead h2{{margin-bottom:10px}}
 .allhead .seg{{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -16px;padding:0 16px}}.allhead .seg::-webkit-scrollbar{{display:none}}
 .allhead .seg button{{flex:none;min-height:34px;font-size:14px}}
 .cards.plain div{{padding:13px 16px;border-radius:0;gap:2px}}.cards.plain li+li div{{box-shadow:inset 0 1px 0 var(--line)}}
 .cards.plain b{{font-size:15.5px}}.cards.plain span{{white-space:normal}}
 .soon li{{padding:10px 0;font-size:14px}}
}}
</style>
<script src="kit.js"></script>
<script>
const q=K.$('#q'),items=K.$$('#list li');
const cat=K.seg(K.$('#cat'),filter);
function filter(){{const w=q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean),c=cat.get();let n=0;
 items.forEach(li=>{{const ok=(c==='all'||li.dataset.c===c)&&w.every(x=>li.dataset.k.includes(x));li.hidden=!ok;n+=ok}});K.$('#none').hidden=n>0}}
q.addEventListener('input',()=>{{filter();if(q.value.trim())K.$('#all').scrollIntoView({{block:'nearest'}})}});
</script>
'''
    out += FOOT.format(up='../') + '</body>\n</html>\n'
    write(os.path.join(ROOT, 'index.html'), out)

def catalog():
    lines = ['# Kazama Kit: tool catalog', '',
             'Free, in-browser tools for creators and small businesses at https://kazamastudio.github.io/tools/.',
             'This file is written by `python tools/_build.py`. Edit TOOLS, APPS and PLANNED in that script, not this file.', '',
             'How a tool is made: markup and script in `tools/_src/<slug>.html`, metadata (title, lede, steps, FAQ, apps) in `_build.py`.',
             'Shared helpers: `tools/kit.js` (drop zone, image loading, zip, copy, progress, drag) and `tools/kit-qr.js` (QR codes, PDF pages, text wrap). Styles in `tools/kit.css`.', '',
             'Bar for a new tool: people must already search for it and use it every week. No novelty tools (the caption formatter and bio fonts were cut for this).', '',
             f'## Built ({len(TOOLS)})', '', '| Tool | Page | Made for | Works for | What it does |', '|---|---|---|---|---|']
    lines += [f'| {t["name"]} | `/tools/{t["slug"]}/` | {", ".join(APPS[a][0] for a in t["made"]) or "all (common)"} | {", ".join(APPS[a][0] for a in t["apps"])} | {t["short"]} |' for t in TOOLS]
    lines += ['', f'## App pages ({len(PAGES)})', '', '| App | Page | Made for it | Also works |', '|---|---|---|---|']
    lines += [f'| {APPS[a][0]} | `/tools/{a}/` | {sum(a in t["made"] for t in for_app(a))} | {sum(a not in t["made"] for t in for_app(a))} |' for a in PAGES]
    lines += ['', f'## Planned ({len(PLANNED)})', '', '| Tool | Page | What it will do |', '|---|---|---|']
    lines += [f'| {n} | `/tools/{s}/` | {d} |' for s, n, d in PLANNED]
    lines += ['', '## Removed', '', '- Caption formatter and Bio fonts: built, then cut as not useful enough. Their pages were deleted.', '',
              '## Rules for every tool', '',
              '- Runs fully in the browser. No uploads, no accounts, no tracking.',
              '- One page per tool, with a plain title people would search for, three steps and a short FAQ.',
              '- Every tool lists the apps it works for (`apps`) and the apps it is made for (`MADE`). App pages show made-for tools first, then common ones.',
              '- Each app should have at least one tool made for it.',
              '- Honest: no tool hides or strips AI labels; the AI checker only reports. Post as image has no app logos or verified badges.',
              '- Quiet Kazama Studio credit in the footer, nothing pushy.',
              '- See tools/REVIEW.md for why each tool is in or out.', '']
    open(os.path.join(ROOT, 'CATALOG.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(lines))

GONE = ['remove-background', 'caption-formatter', 'fancy-fonts', 'whatsapp-dp', 'profile-picture', 'facebook-cover'] + [a for a in ['instagram', 'whatsapp', 'youtube', 'linkedin', 'x', 'threads', 'tiktok', 'facebook'] if a not in PAGES]
def sitemap():
    p = os.path.join(ROOT, '..', 'sitemap.xml'); s = open(p, encoding='utf8').read()
    lm_path = os.path.join(ROOT, '_lastmod.json')
    lm = json.load(open(lm_path, encoding='utf8')) if os.path.exists(lm_path) else {}
    lm.update(MODS); json.dump(lm, open(lm_path, 'w', encoding='utf8'), indent=0, sort_keys=True)
    # drop every tools line, then add them back with dates
    s = re.sub(r'  <url><loc>' + re.escape(SITE) + r'/tools/[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', s)
    rows = [('index.html', SITE + '/tools/')] + [(f'{a}/index.html', f'{SITE}/tools/{a}/') for a in PAGES] + [(f'{t["slug"]}/index.html', f'{SITE}/tools/{t["slug"]}/') for t in TOOLS]
    add = ''.join(f'  <url><loc>{u}</loc>' + (f'<lastmod>{lm[f]}</lastmod>' if f in lm else '') + '</url>\n' for f, u in rows)
    open(p, 'w', encoding='utf8', newline='\n').write(s.replace('</urlset>', add + '</urlset>'))
    json.dump(SHARE, open(os.path.join(ROOT, '_share.json'), 'w', encoding='utf8'), ensure_ascii=False)

if __name__ == '__main__':
    assert not set(APPS) & {t['slug'] for t in TOOLS}
    for t in TOOLS: tool_page(t)
    for g in GONE:
        d = os.path.join(ROOT, g)
        if os.path.isdir(d) and g not in [t['slug'] for t in TOOLS]: shutil.rmtree(d)
    for a in PAGES: app_page(a)
    hub(); catalog(); sitemap()
    print('built', len(TOOLS), 'tools and', len(PAGES), 'app pages')
    for a in PAGES: print(' ', APPS[a][0], 'made', sum(a in t['made'] for t in for_app(a)), 'common', sum(a not in t['made'] for t in for_app(a)))
