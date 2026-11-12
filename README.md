# Agent Notification Agent

A Claude Code skill for hotel and villa-rental operators. When you change pricing, availability, or terms, it drafts a personalised notification for every partner agency in one pass, so you can send them all together and no partner gets a head start.

It is a markdown template. It contains the instructions for Claude Code; you supply the email/Sheets CLI and, if you want a rate card, your own PMS rate tool.

---

## What it does

- **Reads your partner-agency list** from a Google Sheet (name, email, notes, language) or from a short list of emails
- **Checks the list before it writes anything** — a missing email, a duplicate, or a list you do not confirm as complete stops the run
- **Drafts one email per agency** — never BCC, never a group send, so every partner gets a one-to-one message in their language
- **Adds a current rate card** when the change is a rate change and you have set a PMS rate tool
- **Creates drafts by default** — you review the drafts and send them all in one sitting
- **Can run on a schedule** — it reads [AUTONOMY.md](AUTONOMY.md) at every start, keeps a run log, and reports only what needs you. It sends on its own only if you set Level 3, and only inside the limits in that file. See [Run it on its own](#run-it-on-its-own)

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
├── AUTONOMY.md                                     # The level and limits you set
├── .env.example                                    # Reference values for your own wrappers
├── .gitignore
├── LICENSE
├── runs/
│   ├── README.md                                   # Run log and change notice formats
│   ├── .gitkeep
│   └── handoff/
│       └── .gitkeep                                # Change notices in, handoff file out (not in git)
└── .claude/
    ├── settings.example.json                       # Example permissions for a scheduled run
    ├── hooks/
    │   └── send-guard.py                           # Blocks a send command below Level 3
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
  .claude/skills/agent-notification/SKILL.md .claude/settings.example.json
```

`{{EMAIL_CLI}}` is also in `.claude/settings.example.json`, which you need only for scheduled runs.

**The contact Sheet.** One row per agency with the columns Name, Email, Notes/Terms and Preferred language. The skill reads `Sheet1!A1:Z200`; change the tab name and range in step 2 of `SKILL.md` if yours differ.

**The commands in `SKILL.md`** show the shape of each call (read a Sheet, create a draft, print a rate card, send a draft). Your CLI can use other flags. Edit the command blocks to match it, or tell Claude the correct syntax during setup. The send command is used only at Level 3.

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

## Run it on its own

The skill can run without you on a schedule. [AUTONOMY.md](AUTONOMY.md) sets how much it can do. The shipped default is Level 1: it reads, checks and reports, and writes only to `runs/`.

| Level | A scheduled run |
|---|---|
| 0 | does nothing. The skill works only when you ask |
| 1 | checks the partner list and the open change notices, and reports |
| 2 | also creates the drafts for each approved change notice |
| 3 | also sends the complete set for an approved rate or availability notice, inside the limits in `AUTONOMY.md` |

**The input of a scheduled run is a change notice**: a small file in `runs/handoff/` with the change, the effective date, the conditions and an `Approved by` line. The format is in [runs/README.md](runs/README.md). No notice, no drafts. The skill does not find rate changes by itself.

### 1. Set the limits

Open `AUTONOMY.md` and set **Expected partner count** to the number of agencies on your list. A scheduled run creates nothing while the count is `0` or does not match the list.

### 2. Install the permissions

`.claude/settings.example.json` is an example. Claude Code does not read it until you copy it:

```bash
cp .claude/settings.example.json .claude/settings.local.json
```

Do this after setup, because the file stops Claude from editing `AUTONOMY.md` and everything in `.claude/`. `settings.local.json` is in `.gitignore`.

The example allows the Level 1 work only: read the Sheet, list and read drafts, read the date, and write in `runs/`. It denies `rm`, `sudo`, `curl`, `wget`, `git push`, web access and your `.env`. Change the three `{{EMAIL_CLI}}` rules to the commands of your own CLI. Add one rule when you move up a level:

| Level | Add to `permissions.allow` |
|---|---|
| 2 | `"Bash({{EMAIL_CLI}} drafts create *)"` |
| 3 | `"Bash({{EMAIL_CLI}} drafts send *)"` |

If a rate tool is set, also add a rule for it, for example `"Bash(tools/rate_card.py *)"`.

The file also registers one hook, `.claude/hooks/send-guard.py` (needs `python3`). It blocks a Bash command that sends email unless the one `Level:` line in `AUTONOMY.md` has the value 3. It recognises the usual shapes of a send command (`send`, `--send`, `.../drafts/send`, `sendmail`, `mutt` and similar). If your CLI sends with another word, add it to `SEND_TOKENS` in the script. The hook is a backstop, not a security boundary, and it does not see tools that are not Bash (for example an MCP mail tool).

### 3. The command

Run this from the repo root:

```bash
claude -p "/agent-notification Scheduled run." --permission-mode dontAsk
```

- `-p` runs Claude Code without a conversation and prints the report.
- `/agent-notification` starts the skill. "Scheduled run" tells it that no one can answer a question.
- `--permission-mode dontAsk` denies every tool call that would ask for approval. Only the rules in `permissions.allow` and plain file reads in the repo can run.

Run it by hand first and read the report.

### 4. A schedule (example)

One run on each weekday morning is enough, because partner notifications are not urgent to the minute. This is an example `crontab` line for macOS or Linux. It is not tested on your machine: change both paths, and use the full path that `which claude` prints, because cron has a short `PATH`.

```cron
15 8 * * 1-5 cd /path/to/agent-notification-agent && /path/to/claude -p "/agent-notification Scheduled run." --permission-mode dontAsk > runs/last-report.md 2>> runs/cron-errors.log
```

Check after the first scheduled run that `runs/last-report.md` holds a report and not a sign-in error. A cron job does not always have access to the sign-in of your desktop session. Claude Code also has its own schedulers (Desktop scheduled tasks and cloud scheduled tasks); see the [Claude Code scheduling docs](https://code.claude.com/docs/en/scheduled-tasks).

Scheduled runs on a personal Pro or Max plan are subject to Anthropic's usage policy and plan limits; for a heavy or business-critical schedule, use an API key or a team plan.

### 5. Move up a level safely

1. Run 5 working days at the current level.
2. Read `runs/LOG.md`. Go up only if each entry is correct and "Needs you" had no surprise.
3. Change the digit in the `Level:` line of `AUTONOMY.md`, and add the one permission rule from the table above.
4. The first 3 runs with real work at the new level are shadow runs: the skill does the work of the level below and logs what the new level would have done. Read those entries.

To stop every scheduled run, set `Level: 0`. To stop everything, set `Level: PAUSED`. A missing file, a missing `Level:` line or an unknown value also counts as PAUSED.

---

## Troubleshooting

- **A scheduled run reports "permission denied" for a command.** The command is not in `permissions.allow` of `.claude/settings.local.json`, or your CLI uses another syntax than the rule. Run `claude doctor` to see rules that Claude Code rejected.
- **A scheduled run creates no drafts.** Check in this order: the `Level:` line says 2 or 3, Expected partner count equals the list, the notice has `Approved by`, and the run is not one of the first 3 shadow runs.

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

- [`dynamic-pricing-agent`](https://github.com/th1-ai/dynamic-pricing-agent) — proposes the rate change that triggers a partner notification. An approved change reaches this skill as a change notice in `runs/handoff/` (format in [runs/README.md](runs/README.md))
- [`morning-routine-agent`](https://github.com/th1-ai/morning-routine-agent) — the daily briefing. The latest run summary is the last entry of `runs/LOG.md`, and the skill writes its handoff output to `runs/handoff/agent-notification-agent.md`
- [`email-draft-agent`](https://github.com/th1-ai/email-draft-agent) — writes the prose if you want a more bespoke message per agency
- [`crm-pipeline-agent`](https://github.com/th1-ai/crm-pipeline-agent) — tracks any partner-sourced inquiries that come back after a rate update

The full set: [21 AI Agents That Run a Real Hotel](https://th1.ai/agent-stack).

---

## License

MIT — see [LICENSE](LICENSE).
