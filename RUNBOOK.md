# marketingwithprash — 8-hour auto-post run (follow exactly)

Goal of each run: make ONE new ~40 s vertical promo video (animated Prash character + a sample ad for a NEW niche + "posted daily" grid + CTA), host it in this repo, and schedule it in **Metricool only** (never Buffer) on Instagram, TikTok, Facebook and YouTube for the next free slot.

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
5. **Pick the niche.** Next niche in niches.md not already used in log.json. Invent a brand name (must not be a real brand), product, offer.
6. **Write engine/niche.py** for it. Copy the structure of engine/niche_skincare.py and the examples in engine/niches/ (streetwear shows a custom PIL product drawing with `icons.fit_box`). Rules:
   - Every field must exist: LINES (p1,p2,a1,a2,a3,a4,p3,p4), NICHE_WORD(+_SIZE: 190 if ≤8 letters, 160 if 9–10, keep ≤10 letters), BRAND/BRAND_FONT/BRAND_SIZE, PRODUCT_NAME, HANDLE, HOOK(+_SIZE, two lines ≤12 chars each), FEATURES (2 × (icon kind, label ≤16 chars); kinds: play cut cal pen star chart bolt heart leaf drop shield clock check fire c h), PROGRESS_LABEL/PROGRESS_STEP (contains %d, counts 1..7), OFFER (6 strings: big %, "OFF", line, old price, new price, button), FEED_*, colours (BG_IN, BG_OUT, GLOOM_IN, GLOOM_OUT, OFFER_TOP, OFFER_BOTTOM, INK, ACCENT), GRID_LABELS (7 × (label, colour)), product() returning an RGBA drawing via fit_box(img, 480, 980). Optional: AD_MUSIC="beat", CHORDS, SHOP_BAR.
   - Draw a recognisable, appealing product with PIL (shapes, gradients, highlight, a small brand label). No real logos.
   - Prash lines: same character and voice (am_puck), but fresh wording every run; vary the hook and angle (e.g. "3 mistakes brands make", "your competitor is doing this", "watch me turn X into an ad", "POV you hired me"). p1 ≤14 words, p2 names the niche, p3 about posting daily with consistency and quality, p4 ends with: check profile, DM or email in bio, book a call, budget we'll talk. Spell acronyms with spaces (D M, G S M).
   - Ad lines (af_heart voice): a1 = pain-point hook (≤5 words), a2 = "Meet <brand> <product>", a3 = two benefits, a4 = the offer + call to action.
7. **Check stills first:** `cd /home/claude/repo/engine && WORK=/home/claude/work python3 make.py --stills`, then Read /home/claude/work/contact.jpg. Fix any text running off-screen, overlaps, a product that is too small or ugly. Repeat until clean.
8. **Render:** `WORK=/home/claude/work python3 make.py` (≈4 min). Check duration 35–55 s (ffprobe) and look at 3 frames.
9. **Host:** copy final.mp4 → videos/<YYYY-MM-DD>_<niche>_<brand>.mp4 (lowercase, no spaces) and niche.py → engine/niches/<same>.py. `git rm` videos older than 3 days. Append the post to log.json (slot, niche, brand, video). Commit as user prash <jakemanson1170@gmail.com> and `git -c push.negotiate=true push`.
   Public URL: https://raw.githubusercontent.com/jakemanson1170-spec/marketingwithprash-media/main/videos/<file>.mp4 (check with curl -sI that it returns 200).
10. **Schedule in Metricool** (createScheduledPost, blogId 8635435, publicationDate = slot in Asia/Katmandu, autoPublish true), one call per network, all with the same media URL:
   - instagram: instagramData {type REEL, showReelOnFeed true, isAiGenerated true}; caption = hook line about the niche, 2-line "I'm Prash, social media manager & video editor… sample ad I made for a <niche> brand", CTA (DM "GROW" / email / free strategy call, budget discussed), 9–10 hashtags mixing niche tags (#<niche>brand …) and hiring tags (#socialmediamanager #videoeditor #videoads #reelsediting #smallbusinessmarketing #contentcreator #marketingwithprash). firstCommentText = an engagement question.
   - tiktok: one compact caption ≤300 chars with keywords + 7–8 hashtags; tiktokData {privacyOption PUBLIC_TO_EVERYONE, commercialContentOwnBrand true, isAigc true, title short}.
   - facebook: facebookData {type REEL, title "Sample <Niche> Video Ad for <audience>"}; caption like Instagram, 5 hashtags, "Message this page or email …".
   - youtube: youtubeData {type short, privacy public, madeForKids false, isAiGeneratedContent true, category HOWTO_STYLE, title ≤90 chars keyword-first e.g. "I Made This <Niche> Ad for a Brand | Social Media Manager #shorts", 10–12 tags}; description with keywords, email, "new sample ad every day, subscribe".
   Captions must target business owners who hire social media managers / video editors (US & Europe), never claim fake clients or results.
11. Save the 4 Metricool post ids into log.json, commit, push. Report: niche, brand, slot, the 4 plannerUrls.

If a step fails, retry once; if it still fails, report clearly what failed (do not post half-made videos).
