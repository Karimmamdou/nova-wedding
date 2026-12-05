NOVA WEDDING — TEMPLATE 08 · ROYAL HERITAGE
===========================================

Files:
- islamic-editor.html       Editor
- invitation-islamic.html  Invitation / guest view
- assets/intro/             61 sequential JPG frames for the closed-door → open-door intro
- assets/hero-garden.mp4    User-supplied Islamic garden hero background (optimized H.264)
- assets/islamic/           21 transparent PNG decorative assets supplied by the user

Install:
1. Upload the complete template-08 folder into the repository root beside template-07.
2. Keep the assets directory structure unchanged.
3. Open:
   template-08/islamic-editor.html
   template-08/invitation-islamic.html

Editor:
- Bride/groom names and invitation text
- Arabic/English date, time, venue, map URL
- Independent names, heading, and body font settings
- Loads shared fonts from ../assets/fonts/fonts-manifest.json when available
- Gallery uploads (up to six) and MP3 upload
- Show/hide toggles for Quran verse, message, story, countdown, gallery, and location
- Save and preview on the same browser/origin using localStorage + IndexedDB

Intro:
- Starts with frame 001 (closed doors)
- “TAP HERE TO OPEN” triggers the supplied 61-frame opening sequence
- After the final frame, the invitation appears
- No text is baked into the frames

Notes:
- The Quran verse is fixed in the invitation: Surah Ar-Rum 30:21.
- User uploads saved in the browser are local to that browser/device and do not sync between devices.
- Replace default sample names/date/venue in the editor before sharing.
