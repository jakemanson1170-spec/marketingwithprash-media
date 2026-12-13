# Format: services (process). Topic: what happens in a free strategy call. Niche example: online store.
FORMAT = "services"
TOPIC = "what happens in a free strategy call"
BEATS = [
 {"line": "Thinking about booking a free strategy call with me? Here's exactly what happens on that call.",
  "visual": {"type": "title", "tag": "MY PROCESS", "lines": ["The free", "strategy call"], "sub": "What actually happens"}},
 {"line": "First, I listen. Your goals, your customers, and what has worked or flopped so far.",
  "gesture": "open",
  "visual": {"type": "checklist", "title": "Part 1: I listen", "items": [("Your goals", "Sales, leads, bookings?"), ("Your customer", "Who buys, and why"), "What worked so far", "What flopped"]}},
 {"line": "Then I review your page live: your bio, the first seconds of your videos, your captions, and how you ask for the sale.",
  "visual": {"type": "steps", "title": "Part 2: page review", "items": [("Bio & profile", "Clear in 3 seconds?"), ("Your hooks", "First seconds of videos"), ("Captions", "Keywords, one CTA"), ("The ask", "How people buy")]}},
 {"line": "Say you run an online store. We'd compare plain product shots with short videos showing the product in use.",
  "gesture": "point",
  "visual": {"type": "compare", "title": "Online store: example", "left": ("NOW", ["Plain product shots", "Price in caption", "Posting when free"]), "right": ("PLAN", ["Product in use", "Hook, then offer", "Weekly rhythm"])}},
 {"line": "You leave with three quick wins you can use today, even if we never work together.",
  "visual": {"type": "checklist", "title": "You leave with", "items": ["3 quick wins for today", "A content direction", "Honest next steps"]}},
 {"line": "No pressure, no hard sell. Want one? Check my profile, D M or email me, it's in the bio. Budget? We'll talk!",
  "visual": {"type": "cta"}},
]
