# Media Optimization Pipeline (Images & Video) Reference

Covers Features **#74–#96** — exact image/video formats, pixel & KB budgets, responsive `srcset`,
CLS & lazy loading, accessibility alt text, Hero Match Gate, autoplay/poster/caption rules, Media
Audit Checklist, and copy-paste `cwebp` / `ffmpeg` conversion commands.

---

## 1. Image Format Rules (#74–#79)

| Format | Role & Enforcement | Rationale |
| :--- | :--- | :--- |
| **WebP (#74)** | **DEFAULT** for all photos, heroes, cards, avatars, and journal images. | `25–35%` smaller than JPG at equal quality; supports alpha & animation. |
| **AVIF (#75)** | **Large desktop hero ONLY**, served via `<picture>` with WebP + JPG fallbacks. | `40–50%` smaller than JPG, but slow decode on older phones — never use on 50 thumbnail cards. |
| **JPG (#76)** | **Fallback ONLY** (legacy browsers, email) + **MANDATORY for Open Graph (`og:image`)**. | WhatsApp, Facebook, and X/Twitter do not reliably render WebP OG previews. |
| **PNG (#77)** | **ONLY** for logos, icons, diagrams, sharp-text UI screenshots requiring lossless transparency. | **NEVER** for photos (PNG photos are `3–5x` larger). |
| **SVG (#78)** | **ONLY** for vector logos, icons, simple illustrations, and charts. | Infinitely scalable tiny code; never for photographic imagery. |
| **GIF (#79)** | **BANNED (NEVER USE).** Replace with animated WebP or muted looping WebM/MP4. | `5–10x` heavier, 256-color banding, no audio support. |

---

## 2. Image Dimension, Weight & Compression Budgets (#80–#83)

| Asset Slot | Target Dimensions | Aspect Ratio | Format | Max File Size | Ideal Target |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hero / Discover / Article** | `1280x720` | `16:9` | WebP (AVIF optional desktop) | **`< 200 KB`** | `80–150 KB` |
| **Open Graph (`og:image`)** | `1280x720` | `16:9` | **JPG ONLY** | **`< 200 KB`** | `90–150 KB` |
| **Full-Screen Hero** | `1920x1080` | `16:9` | WebP / AVIF | **`< 300 KB`** | `150–250 KB` |
| **Card / Journal Grid** | `800x450` | `16:9` | WebP | **`< 80 KB`** | `40–70 KB` |
| **Thumbnail** | `400x225` | `16:9` | WebP | **`< 30 KB`** | `15–25 KB` |
| **Avatar** | `128x128` | `1:1` | WebP | **`< 20 KB`** | `6–15 KB` |

- **Retina Cap:** NEVER serve `4000px` raw uploads. Hard max **`1920px`** for full-bleed web heroes and **`1280px`** for article heroes — `4000px` adds zero perceived sharpness and destroys LCP.
- **Responsive `srcset` + `sizes` (#81):** Always supply multi-width candidates (`400w`, `800w`, `1280w`, plus `1920w` for full-bleed heroes) so phones download `800w` and desktops download `1280w`.
- **WebP Quality Tiers (#82):**
  - Standard photos: **`75–82`**
  - Hero images containing text overlays: **`85–90`**
  - Blurred background images: **`60–70`**
  - **NEVER `100`** (doubles file weight with zero visible gain).
- **Metadata Privacy Strip (#82):** Always strip EXIF, GPS coordinates, and camera metadata before upload.
- **Lazy Loading & Zero CLS (#83):**
  - Above-the-fold hero ONLY: `loading="eager"` + `fetchpriority="high"` + `decoding="async"`.
  - All below-the-fold images: `loading="lazy"`.
  - ALWAYS declare explicit `width` + `height` attributes (or CSS `aspect-ratio: 16 / 9`) so images never cause Cumulative Layout Shift (CLS).

---

## 3. Alt Text & Hero Match Gate (#84–#85)

- **Alt Text (#84):** Minimum **`15+` characters**, place-specific and descriptive.
  - **FAIL:** `"image"`, `"photo"`, `"beautiful city"`, `"hero"`.
  - **PASS:** `"Kuala Lumpur Petronas Towers at sunset, Malaysia MDAC entry"`.
- **Hero Match Gate (#85 — BLOCK on Fail):**
  - Hero imagery MUST visually match the exact slug/destination/entity.
  - Same hero asset reused **`> 2` times** across the site = **FAIL**.
  - Geo/entity mismatches (e.g., generic Miami coast for Texas, San Francisco Bay for 49ers stadium/Santa Clara, Rome streets for Milan) = **FAIL**.

---

## 4. Video Format, Size, Playback & Accessibility Rules (#86–#94)

### Format Strategy (#86–#88)
1. **WebM (`VP9` + `Opus`) — DEFAULT (#86):** `40–50%` smaller than MP4; primary source for Chrome, Android, Firefox, Edge.
2. **MP4 (`H.264` + `AAC`) — MANDATORY FALLBACK (#87):** Required `<source>` for iOS Safari (which does not reliably play WebM). Always ship **both** WebM first and MP4 second inside `<video>`.
3. **AV1 (#88):** Best compression (`~50%` smaller than H.264), but slow encode & heavy decode on older phones — use for long-form streaming only, **not** hero background loops.

### Video Dimension & Size Budgets (#89)
| Video Type | Dimensions | Aspect | Duration | Format & Hard Cap |
| :--- | :--- | :--- | :--- | :--- |
| **Hero Background Loop** | `1280x720` | `16:9` | `10–15s` | WebM **`< 3 MB`** + MP4 **`< 5 MB`** + WebP poster |
| **Product Demo (Desktop)** | `1920x1080` | `16:9` | `30–60s` | WebM + MP4, **`< 20 MB`** |
| **Product Demo (Mobile)** | `1080x1920` | `9:16` | `30–60s` | WebM + MP4, **`< 20 MB`** |
| **Shorts / Reels / TikTok** | `1080x1920` | `9:16` | `<= 60s` | MP4 H.264 **`< 20 MB`** + burned-in or SRT captions |

- Any hero loop `> 5 MB` or 60s demo `> 20 MB` MUST be re-encoded before shipping.

### Poster, Autoplay, Preload & Captions (#90–#94)
- **Poster & Thumbnail (#90, #94):** ALWAYS supply a curated **`1280x720` WebP `poster`** (and matching thumbnail) — never let a random black/blurry first frame load.
- **Autoplay Contract (#91):** Autoplaying videos MUST include `muted playsinline autoplay loop` with zero sound and no controls; audio plays only after explicit user tap.
- **Preload & Concurrency Limits (#92):**
  - Hero video ONLY: `preload="auto"` (or `metadata` on save-data).
  - Below-the-fold videos: `preload="none"` or `preload="metadata"`.
  - **BANNED:** Autoplay with sound, 4K autoplay on mobile, or **more than 1 autoplaying video** on the same screen.
- **Captions (#93):** Every video containing speech MUST include `.vtt` / `.srt` captions (`<track kind="captions">`) for accessibility, silent autoplay, and SEO.

---

## 5. Exact Conversion Commands (`/ux-media convert`) (#95)

When invoked with `/ux-media convert`, output exact commands tailored to the project's files:

```bash
# 1. JPG / PNG -> WebP (Hero 1280x720, strips EXIF/metadata by default with -metadata none)
cwebp -q 80 -resize 1280 0 -metadata none input.jpg -o hero.webp

# 2. Card WebP (800px wide, q 78) & Thumbnail (400px wide, q 76)
cwebp -q 78 -resize 800 0 -metadata none input.jpg -o card.webp
cwebp -q 76 -resize 400 0 -metadata none input.jpg -o thumb.webp

# 3. Hero with Text Overlay (higher quality 86) or Blurred Background (65)
cwebp -q 86 -resize 1280 0 -metadata none hero-text.png -o hero-text.webp
cwebp -q 65 -resize 1280 0 -metadata none bg.jpg -o bg-blur.webp

# 4. Desktop Hero AVIF (optional progressive <picture> source)
ffmpeg -i input.jpg -vf "scale=1280:-2" -c:v libaom-av1 -crf 32 -still-picture 1 hero.avif

# 5. WebP -> Mandatory OG JPG (1280x720, stripped metadata, progressive)
ffmpeg -i hero.webp -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" -q:v 4 -map_metadata -1 og-image.jpg

# 6. MP4 -> WebM Hero Loop (VP9, muted, 1280x720, target < 3MB)
ffmpeg -i input.mp4 -vf "scale=1280:720:force_original_aspect_ratio=decrease" -c:v libvpx-vp9 -crf 33 -b:v 0 -an -row-mt 1 -deadline good hero-loop.webm

# 7. MP4 -> Compressed Safari iOS Fallback (H.264, muted, faststart, target < 5MB)
ffmpeg -i input.mp4 -vf "scale=1280:720:force_original_aspect_ratio=decrease" -c:v libx264 -profile:v main -pix_fmt yuv420p -crf 25 -movflags +faststart -an hero-loop.mp4

# 8. MP4 with Speech -> WebM (VP9 + Opus) & Compressed MP4 (H.264 + AAC)
ffmpeg -i demo.mp4 -c:v libvpx-vp9 -crf 32 -b:v 0 -c:a libopus -b:a 96k -row-mt 1 demo.webm
ffmpeg -i demo.mp4 -c:v libx264 -pix_fmt yuv420p -crf 24 -c:a aac -b:a 128k -movflags +faststart demo-ios.mp4

# 9. Extract Video Poster Frame as 1280x720 WebP (at 00:00:01)
ffmpeg -ss 00:00:01 -i input.mp4 -frames:v 1 -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" -c:v libwebp -quality 80 poster.webp
```

---

## 6. Media Audit Checklist (#96)

Run every item below during `/ux-media` or `/ux-audit`:

### Every Image
- [ ] Format is **WebP** (or AVIF desktop hero with WebP fallback; PNG/SVG strictly non-photo; zero GIF)?
- [ ] Discover/article hero width `>= 1200px` (`1280x720`) and `<= 1920px` (no 4000px bloat)?
- [ ] File size `< 200 KB` (hero), `< 80 KB` (card), `< 30 KB` (thumb), `< 20 KB` (avatar)?
- [ ] `srcset` + `sizes` (`400w, 800w, 1280w`) configured for responsive photos?
- [ ] EXIF / GPS metadata stripped?
- [ ] `alt` is `>= 15` chars, place-specific, descriptive?
- [ ] Explicit `width` + `height` (or `aspect-ratio`) present (zero CLS)?
- [ ] `loading="lazy"` below fold; `loading="eager" fetchpriority="high"` on hero ONLY?
- [ ] `og:image` is **`1280x720` JPG** (NEVER WebP)?
- [ ] **Hero Match Gate:** Hero matches exact place/slug and is reused `<= 2` times?

### Every Video
- [ ] Both **WebM (VP9)** AND **MP4 (H.264)** `<source>` files served?
- [ ] Autoplay includes `muted playsinline autoplay loop` (zero sound, max 1 autoplaying video/screen)?
- [ ] `1280x720` **WebP `poster`** attribute set?
- [ ] Hero loop `< 3 MB` WebM / `< 5 MB` MP4; 60s demo `< 20 MB`?
- [ ] `.vtt`/`.srt` **captions** included whenever video has speech?
- [ ] `preload="none"` or `preload="metadata"` for all below-the-fold videos?
