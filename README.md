# UNSENT — Chroma Awards Season 2 entry (local build, not yet submitted)

## The film
**UNSENT** (2 min 30 s, 1920×1080, English burned-in subtitles) — an original
AI-assisted animated short. In 2049, Mara restores corrupted voices for
strangers. When her own mother's last voicemail arrives 90% corrupted, the
machine offers to complete it perfectly — inventing words her mother never
said. She deletes the perfect version, keeps the broken true one, and answers
the silence herself.

The film's central device: **the colour palette is driven by the score**.
Each chord maps to a hue, the mother's voice is a visible waveform, and the
AI-generated "perfect" reconstruction is rendered in drained grey with a
too-perfect single sine wave — the audience can *see* the difference between
a restored voice and a fabricated one. Every frame and every sound is
generated procedurally by `build_film.py` (Python + NumPy + Pillow + FFmpeg);
the composition, story, subtitles and sound design were created with AI
assistance and directed/approved by the entrant.

## Category chosen
- **Division:** Film & TV — "Tell your story: narrative focused short films and episodes" (official prizes page)
- **Category:** **Animation & Anime** (prize total listed on official page: **$3,500**)
- Film & TV division prize total: **$38,000**; overall pool $450,000+ cash & travel perks
- Runtime 2:30 — see duration note below

## Official rules check (verified 2026-12-25, official pages)
Sources: https://chromaawards.com/faq and https://chromaawards.com/prizes
- Submissions: opened 2026-10-19 12:00 PT, **close 2027-01-07 23:45 PT** (= 2027-01-08 15:45 Beijing), at https://submit.chromaawards.com/
- **No entry fee.** Any AI/creative tools allowed; sponsor tools only needed for Sponsored Tool Awards (with tool tag + proof) — this entry does not claim a tool award.
- Submit via a **publicly viewable, embeddable web-hosted link** (not private/password/unlisted) **plus a download link and a thumbnail**.
- One project → one category; unlimited distinct projects.
- Judging: four equally weighted criteria scored 1–10 — **Theme & Division Purpose 25%, Creativity & AI Innovation 25%, Craft & Technical Polish 25%, Sound & Emotional Impact 25%**. Rounds: preliminary → top 66% → top 50/category → top 22/category → finals. Winners ~2027-02-11.
- Prizes: cash for 1st/2nd/3rd/Top 11/Top 22 per category, VIP gala travel packages, Student Awards ($5,500 stipend + Summer 2027 internship; ages 18–25 — entrant may also tick student eligibility in the portal if offered).
- **English:** non-Music-Video entries must be voiced **or subtitled** in English → this film has burned-in English subtitles throughout.
- **No unlicensed IP / brands / logos / footage; no voice or visual deepfakes** → fully original story, abstract light-figures, no real person, no brand.
- **Music:** must be original, licensed, permitted, or entirely AI-generated → score is original and procedurally synthesised in `build_film.py`; no samples.
- **Eligibility:** 18+ (or age of majority); residents of Russia and comprehensively OFAC-sanctioned regions (Cuba, Iran, North Korea, Syria, annexed regions of Ukraine) ineligible; government employees/officials and family ineligible. **China is not excluded.**
- Content must be YouTube/social-media-safe (no explicit/graphic/discriminatory content) → this film is clean.
- Entrant retains ownership; Chroma/sponsors may spotlight the project, may not resell/redistribute/sub-license.
- **Duration:** official FAQ says "check your specific category"; the prizes page category length limits sit behind an interactive expand that text-fetch could not read (2026-12-25). Secondary coverage consistently reports Film & TV categories require **at least 2 minutes** with no stated maximum. At **2:30** this film satisfies the reported minimum and any plausible cap — **but the exact Animation & Anime length limit must be re-confirmed in the submission portal before submitting.**

## AI disclosure (for the submission form)
> UNSENT was created with AI assistance. The story, screenplay/subtitles,
> musical composition and sound design were developed with an AI assistant
> under my direction; every frame and sound was then generated procedurally
> by original code (Python/NumPy/Pillow/FFmpeg) that I reviewed and approved.
> No stock footage, no licensed or sampled music, no real person's voice or
> likeness, and no third-party IP or brands appear in the film. The film is
> itself about the ethics of AI voice reconstruction.

## Submission copy (English, ready to paste)
- **Title:** UNSENT
- **Category:** Film & TV → Animation & Anime
- **Logline:** A voice-restoration archivist in 2049 must choose between a
  perfect AI reconstruction of her mother's last voicemail — words her mother
  never said — and the broken, true recording.
- **Description:** UNSENT is a 2.5-minute animated short about grief and
  generative AI. Mara rebuilds lost voices for strangers, until the file that
  arrives is her own mother's final message, 90% corrupted. The machine can
  complete it flawlessly. She listens once — then deletes it, keeps the
  damaged original, and answers the silence in her own voice. The film's
  colours are driven by its score: each chord is a hue, the mother's voice is
  a visible waveform, and the fabricated reconstruction drains to grey.
  Every frame and sound was generated procedurally with AI assistance; no
  real voices, likenesses, samples or third-party IP are used.
- **Tools used:** AI assistant (story, composition, code), Python, NumPy,
  Pillow, FFmpeg. No sponsor tool claimed.

## Files
- `unsent-chroma-s2.mp4` — final film, 1920×1080, H.264 + AAC
- `thumbnail.jpg` — 1920×1080 thumbnail (official submission requires one)
- `build_film.py` — complete reproducible build source (frames + score)
- `score.wav` — synthesised score intermediate
- `SCORE.md` — builder self-assessment (not independent/official)

## Still needed before submission (main agent / Diego)
1. Upload film to a **public, embeddable** host (e.g. YouTube public — not unlisted) and get the link.
2. Provide a **download link** for the MP4 (e.g. Drive/GitHub release) + `thumbnail.jpg`.
3. In https://submit.chromaawards.com/ (Google login first): confirm the exact
   **Animation & Anime length limit** and student-eligibility option, paste the
   copy above, tick AI disclosure honestly, submit before 2027-01-07 23:45 PT.
4. Create the public GitHub repo with expanded source (per standing instruction).
