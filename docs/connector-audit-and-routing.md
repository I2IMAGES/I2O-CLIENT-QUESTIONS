# Connector and plugin audit, plus routing rules

Prepared Dec 10, 2026 for EJ Steele / Inward2Onward. Status: draft for EJ's review.

## 1. Executive summary

- **39 connectors are installed.** 22 are connected and loaded in chat, 5 are connected but off in chat, and 12 are not connected (half-finished sign-ins, disconnected, or never set up).
- **Only 8 showed real use** (6 installed connectors: Firecrawl, Airtable, Supabase, RESEND MCP, Gmail, Wispr Flow; plus the built-in Claude Docs and artifacts) in the 22 Claude Code sessions I could read (Sep 5 to Dec 6, 2026). Firecrawl, Airtable, Claude Docs, Supabase, artifacts and Resend did the work.
- **Your claude.ai account lists 0 plugins.** About 26 plugin bundles still load into sessions (from Cowork or a local install), adding 215 plugin skills on top of your 75 of your own. That is 290 skills competing for the same requests.
- **Three duplicates send Claude two ways for one job:** two Resend connectors, two Cloudflare connectors (one deprecated by its own vendor), and three hosting connectors (Cloudflare, Vercel, Netlify).
- **Composio tells Claude to route everything through Composio.** It was called 0 times. Its standing instruction conflicts with a "one obvious place" rule.
- **Your example rule can't run yet.** Notion is not connected directly. The plugin copy is waiting for sign-in, and Composio was never used for it.

## 2. What the evidence covers (read this before trusting the "unused" column)

| Source | What it gave | Gap |
|---|---|---|
| `ListConnectors` | The full installed list and its connection state | Nothing on usage |
| 22 Claude Code sessions (Sep 5 to Dec 6) | Every tool call I could page through | **Claude.ai chat and Cowork sessions were not visible** (the Cowork filter returned "not currently available"). Long sessions were only partly read. |
| `ListSkills` | 290 enabled skills | — |
| Repo + memory notes | Cloudflare Pages hosting, Airtable base, Floor rate card, Gmail rule | — |

**[Inference]** Some skills of yours (`morning-brief`, `coaching-session-reports`, `calendar-integrity-gate`, `i2o-content-audit`) are built around Google Calendar, Zoom and Canva. Those probably run in chat or Cowork, where I can't see. "Not seen here" does **not** mean "unused". Calendar, Zoom, Calendly and Canva stay on until you confirm.

## 3. Connector-by-connector

Value: **High** = did real work recently. **Keep** = probably used where I can't see, or needed by a skill. **Low** = no evidence and an overlap. **Dead** = not connected, loads nothing.

| Connector | State | Observed use (calls / sessions / last) | Value | Recommendation |
|---|---|---|---|---|
| Firecrawl | On | 41 / 8 / Dec 6. Research, pricing, legal consent rules, vendor docs | High | Keep. Default for research |
| Airtable | On | 24 / 1 / Nov 27. Client Questions base, automations, consent fields | High | Keep |
| Claude Docs | On | 27 / 1 / Dec 6. Checkup playbook, key-revocation article | High | Keep |
| claude-artifacts | On | Read "The Floor" Dec 6; artifacts built in many sessions | High | Keep |
| Supabase | On | 15 / 1 / Nov 6. Senior Watchdog app database | High (project-bound) | Keep while that app lives |
| RESEND MCP | On | 3 / 2 / Dec 6. Logs audit, domain setup | Medium | Keep this one |
| Resend (second connector) | On | 0 | Low (duplicate) | **Turn off** |
| Gmail | On | 3 / 1 / Nov 27, unasked (led to the ask-before-inbox rule) | Medium | Keep; use only when asked |
| Wispr Flow | On | 1 / 1 / Nov 5. Listed folders | Low | **[CONFIRM]** Do you use its meeting notes? If Zoom holds the transcripts, turn off |
| Google Calendar | On | 0 here | Keep (skills depend on it) | Keep |
| Calendly | On | 0 here | Keep (bookings) | Keep |
| Zoom for Claude | On | 0 here | Keep (transcripts) | Keep |
| Canva | On | 0 here | Keep? | **[CONFIRM]** Keep if carousels are made there |
| cloudflare | On | 0 calls, but the live Questions page runs on Cloudflare Pages | Keep | Keep. Default for hosting |
| Cloudflare Developer Platform | On | 0 | Dead weight. Its own notice says "DEPRECATED … use the Cloudflare API MCP server instead" | **Turn off** |
| Vercel | On | 0. An older Vercel build of this page exists | Low | **Turn off** unless a live site still runs there |
| Netlify | On | 0 | Low | **Turn off** |
| Composio | On | 0 | Low, and it conflicts with the routing rules | **Turn off**, unless Notion is only reachable through it (see §5) |
| ElevenLabs (connected) | On | 0 here | Low | **[CONFIRM]** Keep one voice tool |
| Fish Audio | On | 0 here | Low (overlaps ElevenLabs) | **[CONFIRM]** Turn off one of the two |
| Atlassian (Jira/Confluence) | On | 0 | Low | **Turn off** unless a client uses Jira |
| Slack | On | 0 | Low | **[CONFIRM]** Turn off if you don't use Slack with clients |
| Miro | On | 0 | Low | **Turn off** |
| Savee | On | 0 | Low | **Turn off** unless you collect inspiration there |
| Docusign, Indeed, Legal Data Hunter, Postman, Twilio | Connected, off in chat | n/a | None today | **Uninstall** (Docusign: keep if you send contracts) |
| Adobe, Cloudinary, Inkbox, ElevenLabs (agents) | Sign-in never finished | n/a | Dead | **Uninstall** |
| Asana, Coupler.io, Dice, Malwarebytes, ZipRecruiter | Not connected | n/a | Dead | **Uninstall** |
| Google Drive, Sanity, Spotify | Disconnected | n/a | Dead | **Uninstall** (or reconnect Drive if Notion/Docs don't cover your files) |

### Plugins (≈26 bundles, 215 skills)
None appear in your claude.ai plugin list, so they load from Cowork or a local install. **[Inference]** At 290 skills, the odds rise that Claude picks a generic plugin skill over yours. Your Nov 3 "Doctor command (plugin and skill bloat check)" session was looking at the same problem.

| Plugin | Skills | Observed use | Overlaps with your own | Recommendation |
|---|---|---|---|---|
| small-business | 44 | 0 | `proposal-builder` vs your `proposal-outline`; QuickBooks/Shopify you may not use | **[CONFIRM]** Remove unless you run QuickBooks |
| sanity | 16 | 0 (Sanity disconnected) | — | Remove |
| cloudflare | 25 | 0 | — | Keep (your hosting) |
| canva | 15 | 0 | — | Keep if Canva stays |
| superpowers | 15 | 1 (brainstorming) | — | Keep |
| brand-voice | 6 | 0 | `ej-voice` is your single source of voice | Remove: two voice gates means two answers |
| marketing, data, finance, product-management, design, operations | 51 | 0 | Several need sign-ins you never finished (Ahrefs, Klaviyo, Amplitude…) | **[CONFIRM]** Remove the ones you don't recognize |
| productivity | 4 | 0 | `memory-management` vs Claude Code memory | Remove |
| airtable, miro, slack-by-salesforce, zapier, postiz, pdf-viewer, agent-handoff, agent-memory, others | — | 0 | agent-memory failed to connect | Keep airtable and pdf-viewer; review the rest |

## 4. Routing rules

The paste-ready version is in `/CLAUDE.md` at the root of this repo. Summary:

1. Client intake and ledgers → Airtable
2. Research and fact-checking → Firecrawl
3. Documents for others → Claude Docs
4. Pages to view or share → claude-artifacts
5. Pricing → "The Floor" artifact, read first
6. Hosting → cloudflare
7. App database → Supabase
8. Outgoing app email → RESEND MCP
9. Inbox reading → Gmail, only when asked
10. Schedule → Google Calendar + Calendly, through `calendar-integrity-gate` **[CONFIRM]**
11. Coaching transcripts → local folder, then Zoom **[CONFIRM]**
12. Content calendar → Notion (blocked until connected) **[CONFIRM]**
13. Graphics → Canva **[CONFIRM]**
14. Voice → ElevenLabs **[CONFIRM]**

### Lines to add to specific skills (claude.ai skills can't be edited from a Claude Code session)
| Skill | Add this line |
|---|---|
| `morning-brief`, `morning`, `calendar-vs-email` | "Schedule comes from Google Calendar plus Calendly booked events only. Gmail only if EJ asked in this run." |
| `coaching-session-reports`, `mentor-feedback-request`, `next-session-script` | "Transcript: local project folder first, then Zoom for Claude. Never Wispr Flow or a summary in place of the transcript." |
| `i2o-content-audit`, `animation` | "Content calendar lives in Notion; graphics in Canva." |
| `log-in-call-script`, `amplify-*` | "Records go to Airtable only." |
| `morning-agenda-digest` | "Email through RESEND MCP only." |
| `proposal-outline` | "Prices come from The Floor artifact, read at run time." |

## 5. SOP

### Apply the turn-offs (EJ, about 10 minutes)
1. Open claude.ai > **Settings** > **Connectors**.
2. For each row marked **Turn off** or **Uninstall** in §3, click the connector, then **Disconnect** (or **Remove**).
3. Leave every **[CONFIRM]** row alone until you've decided.
4. Plugins: in the Claude desktop app, open Cowork > **Plugins** and remove the bundles you agreed to drop. **[Unverified]** I couldn't see that screen from here, so the menu names may differ.

### Make the rules apply everywhere, not just this repo
`/CLAUDE.md` in this repo only loads in sessions on this repo. To make the rules global:
1. On your Mac, open `~/.claude/CLAUDE.md` (create it if missing) and paste the "Job → connector" table from `/CLAUDE.md`.
2. In claude.ai > **Settings** > **Profile** > personal preferences, paste the same table so chat follows it too.
3. Open each skill in §4 (claude.ai > Customize > Skills > the skill > Edit) and add its line.

### Notion decision (blocks the content calendar rule)
Pick one route:
- **A (recommended):** install Notion's own connector in claude.ai > Connectors, then turn off Composio.
- **B:** keep Composio and connect Notion inside it. The CLAUDE.md rule then says "Notion via Composio", and Composio stays on for that one job.

### Re-audit every quarter
1. Ask Claude: "Re-run the connector audit in docs/connector-audit-and-routing.md."
2. Claude lists connectors, scans recent sessions, and updates §3.
3. Any connector with 0 calls for 90 days and no skill depending on it gets proposed for removal.

### Troubleshooting
| Symptom | Likely cause | Fix |
|---|---|---|
| Claude says a connector "isn't available" | Not signed in, or still loading | Claude runs ToolSearch first; you reconnect in Settings > Connectors |
| Claude used Composio for Gmail | Composio's instruction outranked nothing | Turn Composio off, or make sure CLAUDE.md is loaded |
| Two morning briefs disagree | `morning`, `morning-brief` and `morning-agenda-digest` overlap | Decide which one is canonical |

## 6. Success measures
- Before: 39 installed connectors, 22 loaded, 6 of them seen in use (plus Claude Docs and artifacts); 290 skills.
- Target after the turn-offs: about 12 loaded connectors, every one named in a rule; no job with two candidate connectors.
- Check: a month from now, every connector call in the session scan matches the rule table.

## 7. Open questions for EJ
1. Content calendar: Notion directly (A) or through Composio (B)?
2. Transcripts: Zoom, Wispr Flow, Granola, or the Calendly notetaker? Which one holds them today?
3. Voice: ElevenLabs or Fish Audio?
4. Do you still use Slack, Canva, QuickBooks or Docusign with clients?
5. Is any live site still on Vercel or Netlify?
