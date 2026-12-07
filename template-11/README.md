# Nova Wedding — Template 11 MODERN

## Files
- `template-11-modern.html` — invitation experience.
- `template-11-editor.html` — text editor and preview.
- `assets/modern-intro.mp4` — closed envelope intro, starts only after the visitor taps **TAP HERE TO OPEN**.
- `assets/modern-section-01.mp4` — glass invitation card scene.
- `assets/modern-section-02.mp4` — animated event details background with floral frame, icons, and decorative dividers.

## Upload the two supplied MP4 files
Place the supplied files in `template-11/assets/` using these exact names:
- Intro (closed envelope): `modern-intro.mp4`
- Section 01 (glass card): `modern-section-01.mp4`

Both supplied clips are portrait 9:16, 768×1344, approximately 4.46 seconds. The intro is user-triggered; when it ends, the card scene fades in softly and loops.

## Section 02 — Event details
The second scene uses `modern-section-02.mp4` as its background. The event heading, date, time, venue, dress code, RSVP deadline, and contact details are HTML overlays and can be edited independently in the editor. Use **VIEW EVENT DETAILS** to open the scene and **BACK TO INVITATION** to return.

## Invitation text
The sample wording is based on the supplied reference. All invitation copy is a separate HTML overlay, not baked into the MP4, so bride/groom names, family lines, and date can be changed independently.

## Preview
After uploading both MP4 files:
- Invitation: `https://karimmamdou.github.io/nova-wedding/template-11/template-11-modern.html`
- Editor: `https://karimmamdou.github.io/nova-wedding/template-11/template-11-editor.html`

Note: the editor currently saves to the same browser's localStorage; it is a local preview/editor workflow, not a cloud customer database.


## Experimental vertical-scroll layout
A separate test version is available without replacing the original click-between-scenes experience:
- `template-11-modern-stack.html` — one long invitation; after the visitor opens the intro once, sections 01, 02, and 03 are stacked vertically and navigated by normal scrolling.
- `template-11-editor-stack.html` — editor and preview for the stacked version, including the closing dua text.
- The three section videos are loaded lazily and play/pause as each section enters/leaves the viewport.
- The original `template-11-modern.html` and `template-11-editor.html` remain unchanged as the rollback version.
