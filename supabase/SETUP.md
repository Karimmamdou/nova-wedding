# Nova Wedding — Supabase setup (Template 02)

This integration is prepared in the repository, but it is not live until a Supabase project is connected.

## 1. Create one Supabase project
- Create a project in the Supabase dashboard.
- Start on the Free plan; no paid subscription is needed for the initial pilot.
- Save the database password somewhere safe.

## 2. Create the database and media bucket
- Open SQL Editor in the Supabase dashboard.
- Run the complete contents of `supabase/schema.sql`.
- This creates one `public.invitations` table and one public-read Storage bucket named `invitation-media`.
- Invitation data is stored as JSONB rows. Uploaded couple-specific photos/audio are stored in Storage. Shared template videos and static assets remain on GitHub Pages and are NOT copied for every invitation.

## 3. Create the owner login
- In Authentication > Users, create one owner/admin user.
- Disable public sign-ups in Authentication settings. Do not expose an open registration form.
- Only the trusted owner account should be able to sign in to the editor. RLS binds every invitation and its media to the authenticated owner's user ID. Keep public sign-ups disabled.

## 4. Connect the browser client
Edit `template-02/supabase-config.js` and replace:
- `YOUR_PROJECT_REF` with the Project URL shown in Project Settings > API.
- `YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY` with the project's publishable key (or legacy anon key).

Never put the `service_role` or secret key in this file. Browser code is public.

## 5. Publish a test invitation
- Open `template-02/template2-editor.html`.
- Enter the owner email/password and click **تسجيل دخول الإدارة**.
- Edit the couple's details and Google Maps URL.
- Click **نشر / تحديث الدعوة**.
- Copy the generated public link and open it in an incognito window or another device.

## Data model
- One row per invitation in `public.invitations`.
- `slug` is the unique share identifier.
- `data` stores names, date/time, venue/address, map URL, timeline, intro settings, and other editable invitation fields.
- `status='published'` makes the invitation readable to public visitors.
- The visitor page reads `?invite=<slug>` and fetches that row.
- Photos/audio selected in the editor are uploaded to Storage at publish time and their public URLs are saved in the invitation JSON.

## Important limitations for this pilot
- Template 02 is the first integrated template. Other templates still need their own editor/visitor integration.
- This pilot uses one trusted administrator account. Each invitation row is still owner-scoped, ready for a later multi-customer account model.
- Free projects can pause after a week of inactivity and have usage quotas. Monitor usage before commercial launch.
