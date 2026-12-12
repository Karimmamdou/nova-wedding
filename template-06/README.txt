NOVA WEDDING — FULLA TEMPLATE 06 — REBUILD V2

Project files:
- fulla-editor.html: editor for names, date/time, venue/address, map link, welcome copy, scroll message, language/direction, fonts/sizes, media uploads, and section visibility.
- invitation-fulla.html: guest-facing invitation.
- assets/fulla/intro/: 78 ordered JPG frames supplied in the latest intro ZIP.
- assets/fulla/: extracted artwork from the five supplied Fulla design boards.
- assets/fulla/reference-sheets/: original five reference boards retained unchanged.

INTRO
The supplied 78-frame sequence plays in order at approximately 72 ms per frame (about 5.6 seconds), then fades into the invitation cover. Frames are preloaded to reduce stutter.

DESIGN STRUCTURE
1. Cover / names
2. Welcome parchment and event plaque
3. Countdown
4. Order of the evening timeline and garden illustration
5. Dress code illustration and five-color palette
6. Photo gallery (up to three uploaded images)
7. Location and map link
8. Gifts
9. RSVP
10. Signature footer

EDITOR / STORAGE
- Keep fulla-editor.html and invitation-fulla.html on the same site origin.
- Editor values are stored in localStorage.
- Hero MP4, MP3 music and up to three gallery images are stored in IndexedDB.
- The invitation loads these media from the same browser and same site origin.
- Music playback begins after the visitor's first interaction, as required by browser autoplay policies.
- Hero video is optional and appears as a subtle background layer behind the cover typography.
- RSVP replies are saved to the Supabase `public.rsvps` table, keyed by the published invitation slug (`?invite=<slug>`). Run `supabase-rsvps.sql` once in the Supabase SQL Editor before accepting replies. Replies can be viewed and exported as CSV from fulla-editor.html after admin sign-in. The plain preview link does not save replies.

DEPLOYMENT
Upload the entire contents of this folder to the repository root, preserving lowercase folder names and all nested asset paths. Do not upload only the HTML files.
