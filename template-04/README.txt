NOVA WEDDING — CLASSIC TEMPLATE 04 — V6
CENTRAL SHARED FONT LIBRARY

Project structure:
- /assets/fonts/                 Shared font library for every template
- /assets/fonts/fonts-manifest.json  Font metadata/index
- /template-04/assets/           Template-specific visual assets only
- /template-04/template4-editor.html
- /template-04/invitation-template-4.html

Font library:
- 196 fonts from the four supplied font collections
- Esmeralda Regular, Ever Grace, Grinch Bold, Honey
- Grinch Bold is included in both OTF and TTF formats
- Total selectable font families in the Template 04 editor: 200
- The editor's font selectors read the embedded font catalogue; fonts are loaded from /assets/fonts/.
- The invitation page also defines the font faces so selected fonts render for invitees.

For future templates:
- Keep /assets/fonts/ at the repository root.
- Reference shared fonts from a template folder with ../assets/fonts/<filename>.
- Do not copy the shared font folder into each template.
- Add new fonts to fonts-manifest.json and to the shared font catalogue / @font-face definitions used by the relevant editor and invitation.

Template-specific assets remain in /template-04/assets/.
