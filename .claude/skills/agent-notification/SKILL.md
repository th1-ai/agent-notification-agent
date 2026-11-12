---
name: agent-notification
description: Drafts one personalised email per partner agency (villa agents, rental marketplaces, tour operators) when rates, availability or booking terms change, so every partner hears at the same time. Creates drafts only and never sends. Use when the operator says "notify agents about the price change", "update our agents", "send the rate update to partners", or has just decided a rate, availability or terms change that partners must hear about.
---

# Skill: Agent Price Notification

Draft a notification to every partner agency when pricing, availability or terms change at the property.

> **Template note:** Replace `{{INBOX_PRIMARY}}`, `{{EMAIL_CLI}}`, `{{SHEET_ID_PARTNERS}}`, `{{PARTNER_AGENT_EMAILS}}` and `{{PMS_RATES_TOOL}}` with the values for your setup. See [README.md](../../../README.md#customising) for guidance. If a `{{...}}` placeholder is still present when this skill runs, stop and ask the operator for the value.

## Why this skill exists

A property that sells through several partner agencies must keep them in sync. When a rate or a term changes, **every agency hears at the same time**, so no partner gets a head start on the others. This is a fairness rule. It is the reason for the "complete list or stop" check below.

## Configuration

- **Contact list (preferred):** Google Sheet `{{SHEET_ID_PARTNERS}}`. One row per agency: Name, Email, Notes/Terms, Preferred language.
- **Contact list (quick start):** `{{PARTNER_AGENT_EMAILS}}`. Comma-separated emails. Use this only when no Sheet is set. It has no names, notes or languages, so use a neutral greeting and English.
- **Drafting account:** `{{INBOX_PRIMARY}}`
- **Email and Sheets CLI:** `{{EMAIL_CLI}}`
- **Rate card tool (optional):** `{{PMS_RATES_TOOL}}`

A value of `none` means the operator does not use that item.

The commands below show the shape of each call. The operator supplies the CLI, so use the syntax of the CLI that is installed. If a command fails, show the error and stop. Do not guess at flags that write or send.

## Process

### 1. Confirm the change with the operator

Before you read any contact, make sure you have these facts from the operator:

- What changes (the new rate, the availability window, the new term)
- The effective date
- The conditions (minimum stay, booking window, blackout dates), or "none"
- Which properties or room types it applies to

Ask for anything that is missing. Do not fill a gap with an assumed rate, date or condition. A wrong figure in a partner email becomes a price that the property must honour or retract.

### 2. Read the agency contacts

If a Sheet is set:

```bash
{{EMAIL_CLI}} sheets spreadsheets values get \
  --params '{"spreadsheetId": "{{SHEET_ID_PARTNERS}}", "range": "Sheet1!A1:Z200"}'
```

Change the tab name and the range if the Sheet is laid out differently. Take the name, email, preferred language and notes of each agency row. If the Sheet also holds other contact types, use only the rows that are marked as agents, and ask the operator when the marking is not clear.

### 3. Check that the list is complete

Stop and report to the operator, with no drafts created, if one of these is true:

- The source is empty or cannot be read.
- A row has no email, or the email is malformed.
- The same email appears on two rows.
- The data fills the full range that was read, so more rows can exist below it.

Then show the operator the agency count and names, and ask "Is this every partner?". Continue only on a yes. A partial list breaks the same-time rule, and the operator is the only one who knows if an agency is missing.

### 4. Get the rate card (rate changes only)

If the change is a rate change and `{{PMS_RATES_TOOL}}` is set, pull a current rate card before you write the drafts:

```bash
{{PMS_RATES_TOOL}} --snapshot --format html
```

Check that the figures agree with the change the operator gave in step 1. If they do not agree, stop and show both. The PMS can be behind the decision, or the decision can be mistyped.

If no tool is set, use only the figures the operator gave. Do not build a rate card from memory.

### 5. Write the email

Short, professional and partnership-toned. These are business partners, not guests. Include:

- The change
- The effective date
- The conditions
- The rate card, if step 4 produced one
- One clear line that invites the agency to offer the new rates or terms to its clients

Every agency gets the same facts. Personalise only the greeting, the language and what the Notes column asks for (for example, a format preference). Do not change a rate or a commission for one agency unless the operator says so for that agency.

**Language:** English by default. If the preferred-language column names another language, write that draft in it.

### 6. Create one draft per agency

Create a separate draft for each agency. No BCC and no group email: one partner must not see the list of the others.

```bash
{{EMAIL_CLI}} drafts create \
  --account {{INBOX_PRIMARY}} \
  --to "<agency_email>" \
  --subject "<subject>" \
  --html-body "<html_body>"
```

Use the equivalent draft command of the installed CLI. Use an HTML body so the rate table renders. If one draft fails, continue with the others and list the failure in the report. The set is not ready until every agency has a draft.

### 7. Report to the operator

Finish with a table and a status line:

| Agency | Email | Language | Personalisation | Draft |
|---|---|---|---|---|
| ... | ... | ... | ... | created / FAILED: reason |

- **Change:** one line, with the effective date
- **Drafts:** N created of N agencies
- **Rate card:** attached from the PMS tool / operator figures only / not applicable
- **Next step for the operator:** review the drafts in `{{INBOX_PRIMARY}}` and send them all in one sitting

If a draft failed, say that the set is incomplete and that no draft must be sent until the missing ones exist.

## Guardrails

- **Drafts only.** Do not send, schedule or queue an email, also when the operator asks in the same request. The operator sends from the mailbox after review.
- **All agencies or none.** Do not create drafts for a part of the list, and do not suggest a staggered send.
- **No invented facts.** Rates, dates, conditions, commissions and agency details come from the operator, the contact list or the rate tool. Ask when one is missing.
- **Read-only on the PMS and the Sheet.** This skill does not change rates, availability or the contact list.
- **Always state the effective date** in each email.
- **Do not run twice for the same change** without asking. Duplicate drafts lead to duplicate emails. If the operator corrects a detail, ask if the earlier drafts must be deleted first.
