# marketingwithprash — 8-hour auto-post run (follow exactly)

Goal of each run: make ONE new 30–50 s vertical video with the same animated Prash character and voice, rotating three formats — (1) sample ad for a new niche, (2) Marketing 101 explainer, (3) services / process / behind-the-scenes —, host it in this repo, and schedule it in **Metricool only** (never Buffer) on Instagram, TikTok, Facebook and YouTube for the next free slot.

Fixed facts
- Metricool brand blogId: `8635435`, timezone `Asia/Katmandu` (Nepal, UTC+05:45). Networks: instagram, tiktok, facebook, youtube.
- Slots (Nepal time): 04:45, 12:45, 20:45 = US evening / Europe morning / US morning + Europe afternoon.
- Contact used in every CTA: handle @marketingwithprash, email jakemanson1170@gmail.com, "free strategy call, budget discussed".
- Last slot to fill: 2026-12-30 20:45. After that, do nothing except report that the campaign has ended.

Steps
1. **Date check.** Get the current time (Nepal). Target slot = the first of 04:45 / 12:45 / 20:45 that is at least 60 min from now. If target slot is after 2026-12-30 20:45 → stop and report "campaign finished".
2. **Repo.** `add_repo` jakemanson1170-spec/marketingwithprash-media with push access, clone depth 1 to /home/claude/repo.
3. **Already filled?** If log.json has the target slot, or Metricool `getScheduledPosts` (blogId 8635435, ±15 min around the slot) already shows posts there → stop and report "slot already filled".
4. **Setup.** `pip install --break-system-packages -q kokoro-onnx soundfile`; download models into /home/claude/models:
   `curl -sSL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` and the same for `voices-v1.0.bin`. ffmpeg, Pillow, numpy are preinstalled.
5. **Pick the format (rotate 3 types).** Look at log.json: count posts per `format` ("ad", "education", "services") and pick the least-used one; on a tie use the order ad → education → services. Never use the same format as the post in the slot just before the target slot if another format is tied.
   - **ad** = sample ad for a niche (engine/make.py + engine/niche.py). Next niche from niches.md not used in log.json.
   - **education** = "Marketing 101" explainer (engine/talk.py + engine/episode.py). Next topic from topics_education.md not used in log.json. Teach one concept clearly and correctly, with a concrete example from a niche (rotate niches: café, gym, salon, SaaS, real estate, e-commerce, clinic, restaurant…) so every industry feels covered.
   - **services** = what Prash offers / process / behind-the-scenes (engine/talk.py + engine/episode.py). Next topic from topics_services.md not used in log.json.
   The goal across all three: a viewer feels "this guy really knows marketing and video" — accurate, specific, professional. Never invent statistics, client names or results; a bars visual must carry a note like "Illustration, not a promise".

6a. **ad format → write engine/niche.py** for the niche. Copy the structure of engine/niche_skincare.py and the examples in engine/niches/ (streetwear shows a custom PIL product drawing with `icons.fit_box`). Rules:
   - Every field must exist: LINES (p1,p2,a1,a2,a3,a4,p3,p4), NICHE_WORD(+_SIZE: 190 if ≤8 letters, 160 if 9–10, keep ≤10 letters), BRAND/BRAND_FONT/BRAND_SIZE, PRODUCT_NAME, HANDLE, HOOK(+_SIZE, two lines ≤12 chars each), FEATURES (2 × (icon kind, label ≤16 chars); kinds: play cut cal pen star chart bolt heart leaf drop shield clock check fire c h), PROGRESS_LABEL/PROGRESS_STEP (contains %d, counts 1..7), OFFER (6 strings: big %, "OFF", line, old price, new price, button), FEED_*, colours (BG_IN, BG_OUT, GLOOM_IN, GLOOM_OUT, OFFER_TOP, OFFER_BOTTOM, INK, ACCENT), GRID_LABELS (7 × (label, colour)), product() returning an RGBA drawing via fit_box(img, 480, 980). Optional: AD_MUSIC="beat", CHORDS, SHOP_BAR.
   - Draw a recognisable, appealing product with PIL (shapes, gradients, highlight, a small brand label). No real logos or brand names.
   - Prash lines: same character and voice (am_puck), fresh wording every run; vary the angle ("3 mistakes brands make", "your competitor is doing this", "watch me turn X into an ad", "POV you hired me"). p1 ≤14 words, p2 names the niche, p3 about posting daily with consistency and quality, p4 ends with: check profile, DM or email in bio, book a call, budget we'll talk. Spell acronyms with spaces (D M, G S M).
   - Ad lines (af_heart voice): a1 pain-point hook (≤5 words), a2 "Meet <brand> <product>", a3 two benefits, a4 offer + call to action.
   - Check: `cd /home/claude/repo/engine && WORK=/home/claude/work python3 make.py --stills`, Read /home/claude/work/contact.jpg, fix problems, repeat. Render: `WORK=/home/claude/work python3 make.py`.

6b. **education / services format → write engine/episode.py.** Copy engine/episode_education_example.py or engine/episode_services_example.py. 5–7 BEATS, each {"line": Prash's spoken sentence(s), "visual": {...}, optional "gesture": "open"|"point"}. Total spoken words ≈ 70–110 (≈30–45 s). Beat 1 is always `title` (tag e.g. "MARKETING 101" / "WHAT YOU GET" / "BEHIND THE SCENES", max 2 lines ≤11 chars each preferred, max 3 lines; sub ≤28 chars). Last beat is always `cta` with a line ending: check my profile, DM or email me in the bio, budget we'll talk.
   Visual types and limits:
   - steps / checklist: title ≤24 chars, ≤4 items; item = "text ≤24 chars" or ("text", "sub ≤28 chars")
   - funnel: 3 stages ("NAME ≤8", "sub ≤30")
   - compare: left=("HEAD", [3 rows ≤18 chars]), right=("HEAD", [3 rows])
   - grid: exactly 6 items (icon kind, "label ≤18", "sub ≤22")
   - bars: 2–4 (label, value) + "note" (must say it's an illustration)
   - calendar: 7 short labels + optional "sub" (≤22 chars)
   - phone: shows a client grid being posted (title only)
   - title, cta as above
   Check: `cd /home/claude/repo/engine && WORK=/home/claude/work python3 talk.py --stills`, Read contact.jpg, fix overflow/overlaps, repeat. Render: `WORK=/home/claude/work python3 talk.py`.

7. **Verify the render:** duration 25–55 s (ffprobe), look at 3–4 frames from the final mp4.
8. (reserved)
9. **Host:** copy final.mp4 → videos/<YYYY-MM-DD>_<format>_<niche-or-topic-slug>.mp4 (lowercase, no spaces); copy niche.py → engine/niches/<same>.py (ad) or episode.py → engine/episodes/<same>.py (education/services). `git rm` videos older than 3 days. Append the post to log.json (slot, format, niche/brand or topic, video). Commit as user prash <jakemanson1170@gmail.com> and `git -c push.negotiate=true push`.
   Public URL: https://raw.githubusercontent.com/jakemanson1170-spec/marketingwithprash-media/main/videos/<file>.mp4 (check with curl -sI that it returns 200).
10. **Schedule in Metricool** (captions depend on format: ad → "sample <niche> ad" angle; education → teach-the-tip angle with keywords like social media marketing tips, how to, content strategy, marketing 101, and the niche example; services → "what you get / my process" angle with keywords like hire a social media manager, video editing services, content creation for brands; YouTube title e.g. "<Topic> Explained in 30 Seconds | Marketing 101 #shorts" or "What You Get When You Hire a Social Media Manager #shorts") (createScheduledPost, blogId 8635435, publicationDate = slot in Asia/Katmandu, autoPublish true), one call per network, all with the same media URL:
   - instagram: instagramData {type REEL, showReelOnFeed true, isAiGenerated true}; caption = hook line about the niche, 2-line "I'm Prash, social media manager & video editor… sample ad I made for a <niche> brand", CTA (DM "GROW" / email / free strategy call, budget discussed), 9–10 hashtags mixing niche tags (#<niche>brand …) and hiring tags (#socialmediamanager #videoeditor #videoads #reelsediting #smallbusinessmarketing #contentcreator #marketingwithprash). firstCommentText = an engagement question.
   - tiktok: one compact caption ≤300 chars with keywords + 7–8 hashtags; tiktokData {privacyOption PUBLIC_TO_EVERYONE, commercialContentOwnBrand true, isAigc true, title short}.
   - facebook: facebookData {type REEL, title "Sample <Niche> Video Ad for <audience>"}; caption like Instagram, 5 hashtags, "Message this page or email …".
   - youtube: youtubeData {type short, privacy public, madeForKids false, isAiGeneratedContent true, category HOWTO_STYLE, title ≤90 chars keyword-first e.g. "I Made This <Niche> Ad for a Brand | Social Media Manager #shorts", 10–12 tags}; description with keywords, email, "new sample ad every day, subscribe".
   Captions must target business owners who hire social media managers / video editors (US & Europe), never claim fake clients or results.
11. Save the 4 Metricool post ids into log.json, commit, push. Report: format, niche/topic, slot, the 4 plannerUrls.

If a step fails, retry once; if it still fails, report clearly what failed (do not post half-made videos).
