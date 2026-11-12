# Agent Notification Agent

A Claude Code skill for hotel and villa-rental operators. When you change pricing, availability, or terms, it drafts a personalised notification for every partner agency in one pass, so you can send them all together and no partner gets a head start.

It is a markdown template. It contains the instructions for Claude Code; you supply the email/Sheets CLI and, if you want a rate card, your own PMS rate tool.

---

## What it does

- **Reads your partner-agency list** from a Google Sheet (name, email, notes, language) or from a short list of emails
- **Checks the list before it writes anything** — a missing email, a duplicate, or a list you do not confirm as complete stops the run
- **Drafts one email per agency** — never BCC, never a group send, so every partner gets a one-to-one message in their language
- **Adds a current rate card** when the change is a rate change and you have set a PMS rate tool
- **Creates drafts only** — it never sends. You review the drafts and send them all in one sitting

---

## What you need

- [Claude Code](https://code.claude.com/docs/en/overview) installed
- A command-line tool that can create email drafts in your mailbox and read a Google Sheet (the reference setup uses a Google Workspace CLI named `gws`). It is not included
- A Google Sheet that lists your partner agencies, OR a comma-separated list of agency emails
- (Optional) Your own PMS script that prints a current rate card. It is not included

---

## Quick start

1. **Clone the repo:**

   ```bash
   git clone https://github.com/th1-ai/agent-notification-agent.git
   cd agent-notification-agent
   ```

2. **Open Claude Code** from the project root:

   ```bash
   claude
   ```

3. **Let Claude set it up with you.** Paste this as your first message:

   > Read README.md and set this skill up with me. Ask me for each placeholder value in the Customising table, one at a time, then write the values into `.claude/skills/agent-notification/SKILL.md`. Do not create or send any email.

   Or fill in the placeholders by hand — see [Customising](#customising).

4. **Check the setup** — see [Verify it works](#verify-it-works).

5. **Use the skill:**

   > "Notify our partner agents: from 1 March the weekly rate is 9,500, minimum stay 7 nights."

   Claude Code loads the `agent-notification` skill when your request matches it. You can also start it yourself with `/agent-notification`.

---

## File structure

```
agent-notification-agent/
├── README.md                                       # This file
├── .env.example                                    # Reference values for your own wrappers
├── .gitignore
├── LICENSE
└── .claude/
    └── skills/
        └── agent-notification/
            └── SKILL.md                            # The skill definition
```

---

## Customising

The skill file uses placeholders so it fits any email and PMS stack. Claude Code reads the values from `SKILL.md`, so replace each placeholder there before the first run:

| Placeholder | What to put | Example |
|---|---|---|
| `{{INBOX_PRIMARY}}` | Mailbox that holds the partner drafts | `info@yourhotel.com` |
| `{{EMAIL_CLI}}` | Base command of your email + Sheets CLI | `gws` |
| `{{SHEET_ID_PARTNERS}}` | Google Sheet ID of the agency contact list, or `none` | `1AbCdEf...` |
| `{{PARTNER_AGENT_EMAILS}}` | Comma-separated agency emails if you have no Sheet, or `none` | `agent1@example.com,agent2@example.com` |
| `{{PMS_RATES_TOOL}}` | Your script that prints a current rate card, or `none` | `tools/rate_card.py` |

Use a text editor, the first-run prompt above, or one `sed` pass (macOS syntax; on Linux use `sed -i` without the `''`):

```bash
sed -i '' \
  -e 's|{{INBOX_PRIMARY}}|info@yourhotel.com|g' \
  -e 's|{{EMAIL_CLI}}|gws|g' \
  -e 's|{{SHEET_ID_PARTNERS}}|1AbCdEf...|g' \
  -e 's|{{PARTNER_AGENT_EMAILS}}|none|g' \
  -e 's|{{PMS_RATES_TOOL}}|none|g' \
  .claude/skills/agent-notification/SKILL.md
```

**The contact Sheet.** One row per agency with the columns Name, Email, Notes/Terms and Preferred language. The skill reads `Sheet1!A1:Z200`; change the tab name and range in step 2 of `SKILL.md` if yours differ.

**The commands in `SKILL.md`** show the shape of each call (read a Sheet, create a draft, print a rate card). Your CLI can use other flags. Edit the three command blocks to match it, or tell Claude the correct syntax during setup.

**`.env.example`** is a worksheet for the same five values, and a starting point if your own wrapper scripts read a `.env`. The skill itself does not read `.env`.

---

## Verify it works

1. No placeholder is left in the skill file. This command prints nothing when setup is complete:

   ```bash
   grep -n '{{' .claude/skills/agent-notification/SKILL.md
   ```

2. In Claude Code, type `/` and check that `agent-notification` is in the list.

3. Do a dry run:

   > "Use the agent-notification skill for a test: read the partner list and show me the agencies you find. Do not create any drafts."

   The agency count and names must match your Sheet.

---

## Troubleshooting

- **The skill does not start on its own.** Start it with `/agent-notification`. If it is not in the `/` list, check that you started `claude` in the repo root and that the path is exactly `.claude/skills/agent-notification/SKILL.md`.
- **A command fails.** The command blocks are examples. Replace them with the syntax of the CLI you have installed, and check that the CLI is signed in to the mailbox and can open the Sheet.
- **The skill stops at the list check.** That is by design. Fix the row it names (missing email, duplicate) or confirm the list, then run it again.
- **A draft is missing.** The report marks failed drafts. Do not send the others until every agency has a draft.

---

## Per-agency preferences

Put lasting preferences (for example "wants the rate card as a PDF", "write in French") in the Notes/Terms and Preferred language columns of the contact Sheet. The skill reads them on every run.

For rules that apply to every notification (a sign-off, a standard subject line), add them to `SKILL.md`, or to a `CLAUDE.md` file in the project root, which Claude Code loads in every session.

---

## Related agents

This skill works well alongside:

- [`dynamic-pricing-agent`](https://github.com/th1-ai/dynamic-pricing-agent) — proposes the rate change that triggers a partner notification
- [`email-draft-agent`](https://github.com/th1-ai/email-draft-agent) — writes the prose if you want a more bespoke message per agency
- [`crm-pipeline-agent`](https://github.com/th1-ai/crm-pipeline-agent) — tracks any partner-sourced inquiries that come back after a rate update

The full set: [21 AI Agents That Run a Real Hotel](https://th1.ai/agent-stack).

---

## License

MIT — see [LICENSE](LICENSE).
