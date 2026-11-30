# Pakka Na? pitch deck content

## 1. Pakka Na?

Say it. Count on it.

Voice-first work records for India’s custom-work businesses.

## 2. The problem

Custom work is agreed through conversation, but remembered through memory, paper scraps and scattered chats.

- A repair detail gets missed.
- Price or advance becomes disputed.
- Delivery expectations change without a shared record.
- Form-based software slows the counter conversation.

## 3. Who feels it

Primary user: the owner or worker in a neighbourhood custom-work business.

Initial examples include tailors, jewellery repair shops, appliance repair counters, fabricators, printers and mechanics. The pain occurs whenever a customer explains a custom job, often several times every working day.

The first launch wedge is urban and tier-2/tier-3 businesses already using Android phones and WhatsApp.

## 4. The voice-first product

1. The owner describes the business once.
2. Pakka Na? suggests reusable Pakka Points.
3. The owner marks only critical details as required.
4. During the real customer conversation, the owner taps Talk.
5. Review converts speech into a structured work slip and highlights missing details.
6. The owner resumes the same conversation, fills gaps and reviews again.
7. Two spoken Pakkas add an “Agreed while talking” tag.

## 5. Working core flow

During a Pakka, the interface has only three controls:

- New
- Talk, Pause or Resume
- Review

The transcript autosaves. Raw audio is not stored. Review can read the completed summary aloud on the same phone.

## 6. Jewellery repair example

“Customer name is Asha. Repair the broken clasp on her gold chain and polish it. Total is ₹1,200. Advance is ₹500. Collection is Saturday evening. Pakka na? Pakka.”

Captured output:

- Customer: Asha
- Item: Gold chain
- Repair: Replace broken clasp and polish
- Price: ₹1,200
- Advance: ₹500
- Collection: Saturday evening
- Tag: Agreed while talking

## 7. Why voice wins

The input already exists as speech. The customer and owner are talking while inspecting a garment, ornament, vehicle or device. Voice keeps both people in the conversation and removes a separate form-filling step.

The phone remains the shared interaction surface. Review gives a visible and spoken checkpoint before the customer leaves.

## 8. Technical design and dependencies

Phone browser speech recognition and speech synthesis feed a Django application backed by PostgreSQL.

Deterministic application logic handles required fields, versions, status and double-Pakka detection. Optional Gemini extraction proposes structured values with transcript evidence. Rules mode works with no API key.

Dependencies and risks:

- Browser speech recognition: availability and accent accuracy vary by device.
- Gemini Developer API: usage cost, quota and availability can change.
- Render: free services may sleep and free database terms can change.
- WhatsApp Cloud API: templates, approval and per-message costs apply to the roadmap, not the prototype.

## 9. Market and rollout

Beachhead: independent tailors and jewellery repair counters in Bengaluru and Karnataka.

Rollout:

1. Founder-led onboarding for 20 businesses.
2. Measure whether owners complete real Pakkas without help.
3. Expand through trade associations, wholesalers and local software resellers.
4. Add business templates and regional-language evaluation based on actual usage.

Revenue hypothesis: free trial followed by a low monthly business subscription. Validate willingness to pay before fixing price.

## 10. Success measures and main risk

Prototype targets:

- At least 70% of started Pakkas reach Review.
- At least 60% of required-field gaps get resolved before the owner starts a new Pakka.
- Median time from Pause to reviewed summary stays below 20 seconds.
- At least 40% of pilot businesses use Pakka Na? on five or more days in a month.

Main risk: speech recognition may fail in noisy, mixed-language shops. Mitigation combines editable transcript fallback, visible evidence, short required-field prompts and later evaluation on real shop audio conditions.

## 11. WhatsApp confirmation roadmap

After owner review, the customer receives exactly two messages:

1. A voice note reading the approved summary.
2. The same written summary with **Pakka** and **Request change** actions.

Only the customer’s Pakka action becomes final customer confirmation. The spoken double-Pakka remains a separate “Agreed while talking” tag.

## 12. Close

Pakka Na? turns the conversation that already happens into a work record both sides can count on.

Say it. Count on it.
