# Pakka Na? demo script

Target length: 2 minutes 35 seconds. Keep the recording below the three-minute limit.

## 0:00–0:15 — Problem

“Across India, custom work is agreed through fast, multilingual conversations. Tailors, jewellers and repair shops remember details in their heads, loose notes or chats. A missed price, repair detail or delivery date creates rework and distrust.”

Show the Pakka Na? home screen.

## 0:15–0:35 — One-time setup

Open the profile circle and show **Edit business profile** and **Edit Pakka Points**.

“The owner describes the business once and chooses which details matter. Everything starts optional. The owner can make only the critical fields required and change them later.”

Briefly show the fields screen. Do not edit fields during the recording.

## 0:35–1:25 — Voice-first core flow

Start a new Pakka and tap **Talk**. Say:

> Customer name is Asha. Repair the broken clasp on her gold chain and polish it. Total is 1,200 rupees. Collection is Saturday evening.

Pause and tap **Review**.

“Pakka Na? turns the conversation into a structured work slip. It never invents a missing value. Here it flags the required advance.”

Tap **Resume** and say:

> Advance is 500 rupees. Pakka na? Pakka.

Return to Review.

“The two spoken Pakkas add an ‘Agreed while talking’ tag. They do not pretend to be a legal signature.”

Tap the summary once so the phone reads it aloud.

## 1:25–1:48 — History and corrections

Open the profile circle, choose **All Pakkas**, and open the record.

“The transcript and structured values are saved, while raw audio is not stored. The owner can find every Pakka and create a later corrected version without erasing the earlier one.”

## 1:48–2:12 — Why voice and architecture

“Voice is the main input because the work is already being agreed aloud, often while both people are handling an item. The prototype uses browser speech recognition, Django and PostgreSQL. It works without an AI key through deterministic rules, with optional Gemini extraction and evidence.”

Show the architecture slide.

## 2:12–2:35 — Roadmap and close

Show the WhatsApp roadmap slide.

“Next, after owner review, the customer receives exactly two WhatsApp messages: first a voice note, then the same written summary with Pakka and Request change. Pakka Na? turns a spoken promise into a record both sides can count on.”

End on the title slide: **Pakka Na? — Say it. Count on it.**

## Recording checklist

- Use Chrome and a phone-sized window.
- Start from the home screen with the profile circle visible.
- Keep the mouse still while speaking.
- If browser recognition fails, paste the exact transcript and say that typed fallback is included for unreliable devices.
- Do not claim WhatsApp works in the prototype.
- Do not show API keys, emails, browser bookmarks or other personal tabs.
- Record only the application window, not the full desktop.
