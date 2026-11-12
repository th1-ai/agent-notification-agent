# runs/

The memory of the `agent-notification` skill. Git ignores everything in this folder except this file, because the content can hold partner names and rates.

| Path | Written by | Purpose |
|---|---|---|
| `runs/LOG.md` | the skill | One entry per run, newest last. The skill reads the recent entries before it acts, so it does not draft or send the same notice twice. |
| `runs/handoff/change-<id>.md` | you, or a pricing workflow you run | A change notice: one change that partners must hear about. This is the input of a scheduled run. |
| `runs/handoff/agent-notification-agent.md` | the skill | The handoff output for other agents: the state of each notice after the latest run. Replaced on every run. |
| `runs/last-report.md` | your scheduler (optional) | The report of the latest scheduled run. |

## Log entry format

```markdown
## 2027-02-20 08:15 | Level 2 | scheduled
- Checked: contact list (12 agencies, count OK), 1 open notice, rate card (agrees)
- Actions taken: notice 2027-03-01-weekly-rate: 12 drafts created (ids: d-101 ... d-112), read back OK
- Actions proposed: send the 12 drafts in one sitting
- Shadow: none
- Errors: none
- Needs you: review and send the drafts for 2027-03-01-weekly-rate
```

`Needs you: nothing` when no item needs the operator. A notice id that appears under "Actions taken" as `drafts created` or `sent` is done. The skill does not act on it again.

## Change notice format

Save one file per change as `runs/handoff/change-<id>.md`. The skill acts on a notice only when `Approved by` is filled.

```markdown
# Change notice
Id: 2027-03-01-weekly-rate
Type: rate
Change: The weekly rate is 9,500 from 1 March.
Effective date: 2027-03-01
Conditions: minimum stay 7 nights
Applies to: all room types
Source: operator
Approved by: 
```

- `Type` is one of `rate`, `availability`, `terms`, `commission`.
- `Source` says where the change comes from, for example `operator` or a proposal from [`dynamic-pricing-agent`](https://github.com/th1-ai/dynamic-pricing-agent). A proposal is not an approval: a person fills `Approved by` with a name and a date.
- The skill adds a `Status:` line (`drafted` or `sent`, with the date) when it has acted. Do not edit a notice that has a status. Write a new notice and tell the skill in a conversation that it corrects the old one.

## Handoff output format

`runs/handoff/agent-notification-agent.md` holds no email text and no partner addresses:

```markdown
# agent-notification-agent handoff
Updated: 2027-02-20 08:15
Level: 2

| Notice id | Type | Effective date | Status | Agencies |
|---|---|---|---|---|
| 2027-03-01-weekly-rate | rate | 2027-03-01 | drafted | 12 of 12 |

Needs you: review and send the drafts for 2027-03-01-weekly-rate
```

`Status` is one of `not ready`, `reported`, `drafted`, `sent`, `failed`.

## Who reads this folder

The latest run summary is the last entry of `runs/LOG.md`. [`morning-routine-agent`](https://github.com/th1-ai/morning-routine-agent) can read it, with the `Level:` line of `AUTONOMY.md`, to show what this agent did and what needs you. [`crm-pipeline-agent`](https://github.com/th1-ai/crm-pipeline-agent) can read the handoff file to know which rate update partners received and when.
