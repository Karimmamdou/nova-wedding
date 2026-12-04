# NOVA WEDDING — VALANTINO TEMPLATE 05 — V1.1

This update keeps the original Template 05 editor and invitation data model, preserves the shared font library in the repository root, and improves the invitation asset composition.

## Upload
Replace the existing `template-05` folder in the `main` branch with this complete `template-05` folder.
Do not replace the repository-root `assets/fonts` folder.
Do not change Template 04.

## Required structure
- `template-05/template5-editor.html`
- `template-05/invitation-template-5.html`
- `template-05/assets/*` (all Valantino visual assets and the hero curtain video)
- Shared fonts remain at `../assets/fonts/` from the Template 05 pages.

## V1.1 changes
- All local invitation asset paths are explicit relative paths (`./assets/...`).
- The ornate frame is layered above the card surface so it remains visible.
- Added the floral garland, leaf sprigs, wedding rings, flower tassel, flower urn, champagne coupe and decorative bouquet placements.
- Added restrained floating motion to selected decorative elements only.
- Kept the curtain hero video, vertical linen texture, scroll reveal, and hero fade behavior.
- Added lazy loading/async decoding for decorative images and a graceful fallback for missing decorative assets.
- No intro is included in this stage.
