NOVA WEDDING EDITOR V1
======================

Files:
- index.html: Admin dashboard (projects list)
- editor.html: Admin editor form
- preview.html: Separate invitation preview/rendering engine

How to test:
1. Extract the ZIP.
2. Open index.html in the same browser where you will test.
3. Create a new invitation or edit the sample.
4. Save changes, then open Preview.
5. The preview reads the selected project's JSON data from browser Local Storage.

Important V1 limits:
- This is a functional front-end prototype, not yet a hosted multi-user application.
- Data is stored in this browser only (Local Storage); clearing browser data removes projects.
- Preview must be opened in the same browser profile and origin as the dashboard/editor.
- The RSVP form is still demo-only. Supabase database integration and server-side persistence are next.
- Publishing currently changes a local status only; public per-couple URLs require hosting plus a database-backed project API.
- Template choices in V1 are visual variants over the approved cinematic engine. Dedicated independent artwork/layouts for Floral and Classic are a later task.
- The large preview HTML includes the current embedded sequence frames and background image.
