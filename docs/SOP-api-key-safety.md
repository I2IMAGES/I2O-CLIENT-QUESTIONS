# API key safety: Dec 2026 Resend key incident and SOP

Last updated: Dec 6, 2026

**This repo is public.** The filled-in key register (section 5) does not belong here. Keep it in a private place (a password manager note or a private Airtable base). This file holds the record of what happened, the procedures, and a blank template.

## 1. Executive summary

- **What happened:** On Dec 5–6, 2026, Resend emailed EJ that the API key named **"Perplexity"** (created May 30, 2026) "was found exposed" and had been revoked. The "location" link in that email pointed to Pipedream's public incident page, `https://status.pipedream.com/incidents/b0z0nrj3gdk9`.
- **Cause:** a breach at Pipedream, a third-party integration company (3,000+ prebuilt app connectors). Workday announced it was acquiring Pipedream on Nov 19, 2025. Perplexity's connector page says some connectors are "available through Pipedream, Inc." and that "Pipedream will be a data sub-processor." The key had been pasted into a Perplexity connector, so a copy sat with Pipedream.
- **Effect found so far:** no sign of misuse. The Resend logs for the breach window show only sends and reads of sent mail. Every email went to EJ's own address with subjects from EJ's own automations.
- **What was done the same day:**
  - EJ deleted every unused key.
  - The Questions page key was changed to **Sending access** only.
  - Keys kept (Dec 6 screenshot): I2O-CLIENT-QUESTIONS, I2O Notifications and grant-agent. All three are **Sending access**.

## 2. Problem statement

- **A key was stored by a company EJ didn't know was involved.** The only disclosure was a sub-processor line in Perplexity's connector terms.
- **Before this incident:**
  - There was no list of which key lived in which tool. Answering "what does this key touch?" took screenshots and an hour.
  - Five keys had **Full access** (create keys, change domains, read all mail). Four of them showed no use in 4 to 9 months.
  - The Questions page key had Full access, although this repo's README called it a "sending key". Nobody checked.
  - EJ's watchdog alerts send through the same Resend account they monitor. If Resend access breaks, the alarm breaks too.

## 3. Pipedream timeline (quoted from their incident page, verbatim where in quotes)

| Date (2026) | Event |
|---|---|
| Dec 2 | "an attacker was able to exploit a vulnerability to gain access to our development environment" |
| Dec 3 | A second flaw in the Workspace Invitation system let the attacker "join a limited number of Pipedream workspaces and exfiltrate some static API keys", and "make calls on behalf of some end users to third-party systems" |
| Dec 4 | Pipedream "proactively took the Pipedream service offline" |
| Dec 5 | Pipedream asked vendors to revoke affected end-user keys. Resend revoked EJ's key and emailed EJ |

## 4. Findings in EJ's Resend account (Dec 6)

| Check | Result |
|---|---|
| Sent emails, last 15 days | All to EJ's own address, all from EJ's automations (agendas, In-Call Scripts, Slack-down and watchdog alerts) |
| API logs, last 7 days (44 calls) | All `200`. Only `POST /emails` and `GET /emails…`. No key, domain or webhook changes |
| Request sources, Nov 12 to Dec 5 (Phoenix time) | Every logged request came from user agent `resend-remote-mcp`, the Resend connector EJ's Claude scheduled tasks use. None from Pipedream, Perplexity or any other source. The Dec 4 reads were EJ's own Claude tasks. Read on Dec 6 by Claude through the Resend connector |
| Still open | What the "Perplexity" key was connected to inside Perplexity. Perplexity could not tell EJ |
| Questions page | Email is off (`/api/health` shows `"emailEnabled": false`). Not affected |

**Result:** the daily emails go through the Resend connector, not through API keys, so they don't depend on the revoked key.

## 5. Key register (template, fill it in privately)

One row per key or connection. Never write the key itself, or any part of it.

| Service | Key or connection name | Permission | Where it's pasted or connected | What it does | Created | Last checked | Owner |
|---|---|---|---|---|---|---|---|
| Resend | | Sending access / Full access | | | | | |

Rules:
- One key per tool. Never share a key between two tools.
- Name the key after the tool that holds it, so an alert says straight away where to look.
- Sending access unless the tool must read mail or manage the account. Write down why if it's Full access.

## 6. Standard operating procedures

### 6.1 Before connecting any tool to a business account
1. **Look for a sub-processor line.** Check the connector page or terms for "sub-processor", "available through" or "powered by". If you find one, write that company in the register too: your key will live there.
2. **Prefer "Sign in with…" (OAuth) over pasting a key.** A sign-in can be revoked from your own account page in one click. A pasted key sits in someone else's database.
3. **If you must paste a key:**
   - Create a new one just for that tool, with the lowest permission that works.
   - Limit it to one domain where the service allows.
4. Add the row to the register before you close the tab.

### 6.2 Quarterly review (10 minutes, first Monday of Jan, Apr, Jul, Oct)
1. Resend → **API Keys**. Delete any key showing **No activity**, or last used more than 60 days ago, unless the register says why it's kept.
2. Any **Full access** key: confirm the register gives a reason. If not, replace it with a Sending-access key.
3. Google account → **Security** → **Your connections to third-party apps & services**. Remove anything you don't recognize or no longer use. Do the same in Slack and Airtable.
4. Update **Last checked** in the register.

### 6.3 When a "key exposed" or "breach" email arrives
1. **Don't click the email's links blind.** Open the service by typing its address, then check that the alert is real (the key name and prefix match your API Keys page).
2. Find the key in the register: where it lives and what it does.
3. Check the service's sent and activity logs from **the breach date given in the notice**, not just since the email. Look for recipients, recipients' domains or actions you don't recognize.
4. Check whether any automation used that key. Those automations are now broken, and their failure alerts may be too.
5. Replace only the keys that need replacing, at the lowest permission. Update the register.
6. Write a short record like this one.

### 6.4 Troubleshooting
| Symptom | Likely cause | Fix |
|---|---|---|
| A daily email stops arriving after a key alert | The automation used the revoked key | Create a new Sending-access key, paste it into that automation, run it once by hand |
| A key shows "No activity" but you think it's in use | It isn't. Or the tool uses a sign-in connection instead | Check the tool's own settings for how it connects |
| You can't tell where a key lives | No register entry | Revoke it. Whatever breaks will tell you, then record it |

## 7. Questions page specifics

- The Cloudflare secret `RESEND_API_KEY` is only used when `EMAIL_ENABLED` is `true`. It's `false`, because alerts come from Airtable.
- **Recommended:** while email stays off, delete `RESEND_API_KEY` from Cloudflare (Workers & Pages → i2o-client-questions → Settings → Variables and Secrets → Production). A key that isn't stored can't leak. If email is turned on later, create a new Sending-access key limited to inward2onward.com at that time.

## 8. Next steps

**Immediate**
- [x] Find which source made the Dec 4 reads (done Dec 6: EJ's own Claude tasks, via the Resend connector).
- [ ] Fill in the register privately for the remaining keys.

**Short term**
- [ ] Add a failure alarm that doesn't go through Resend (for example a Slack message or text when the morning email doesn't send).
- [ ] Review every Perplexity connector EJ has added. Revoke any key that was pasted into one, and remove sign-in access where it's no longer needed.

**Long term**
- [ ] Run 6.2 every quarter.
- [ ] Apply 6.1 to every new automation built for I2O or for clients.

## 9. Results

| | Before (Dec 5) | After (Dec 6) |
|---|---|---|
| Resend keys | 8, including the revoked one | 3 |
| Full-access keys | 5 | 0 |
| Keys with no use in 60+ days | 4 | 2 to 3: I2O Notifications and I2O-CLIENT-QUESTIONS show "No activity", grant-agent last used about 2 months ago. Each needs a reason in the register or deletion (SOP 6.2) |
| Written record of where each key lives | None | Template here, filled-in copy kept privately |
