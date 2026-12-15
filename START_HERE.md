# START HERE: Questions for EJ page

The one status file for this project. Any Claude session working on the page, the Airtable base or the Cloudflare settings reads this first and updates it before it stops, so EJ never has to repeat work or retest what's already done. Full detail is in `docs/SOP-questions-page.md`.

## Last session: December 15, 2026 (everything live)

**Working and tested live (Nov 27):**
- Form at https://i2o-client-questions.pages.dev saves every question to Airtable (Client Questions > Questions, Status New), through the automation "Save questions from the Questions for EJ page". The Airtable token is still refused (403); the webhook makes that harmless.
- EJ gets one email per question at ai@inward2onward.com from "Email EJ when a website question arrives (v2)". EJ confirmed it arrives.
- Clear form messages, no past dates, "Send another question".

**Email permission: live and tested (Dec 15):**
- The form has the optional, unticked "OK to email" checkbox (PR i2images/i2o-client-questions#3, merged).
- Both Airtable automations are published (switching an automation OFF then ON publishes its latest changes; confirmed through the Airtable API).
- Four live tests through the real form (permission yes/no × background yes/no): records saved with the right consent values and wording; four alert emails sent. Test records deleted.

**Nothing waiting on EJ.**

**Decisions (EJ):**
- No automated email to clients, ever. EJ replies personally, and only to clients with OK to email ticked.
- The consent box stays optional and unticked (see the SOP for why).

**Test records:** delete any record whose name starts with "TEST" once its check is done. One left by EJ on Dec 15 ("TEST - EJ Steele"); EJ decides whether to delete it.

**Where work happens:** this repo is the source of truth. Claude Code project "client-question-portal-project" was told about this file on Dec 15, 2026.
