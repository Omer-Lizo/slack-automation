---
name: qa-bug-agent
description: Automatically processes bug reports from the QA Slack channel, creates Jira issues, and sends DM notifications. Triggered by Slack Workflow when users post images with bug descriptions.
---

# QA Bug Agent Skill

Automatically process bug reports posted to the #qa channel, create Jira tickets, and notify the team.

## Context

- **QA Channel ID**: C0A65KQUPRB
- **Notification User ID**: U0A967EC6R1 (Omer)
- **Jira Project**: APP
- **Jira Instance**: lizo.atlassian.net

## Workflow

When triggered with a bug report from the QA channel:

### 1. Extract Bug Information

From the posted message and screenshot, extract:
- **Title**: Brief description of the bug
- **Steps to Reproduce**: How to recreate the issue
- **Expected Behavior**: What should happen
- **Actual Behavior**: What actually happens
- **Environment**: Browser, device, URL if visible in screenshot
- **Severity**: Critical / High / Medium / Low

If the screenshot contains a URL, extract it. Analyze the image to understand the visual bug or error shown.

### 2. Create Jira Issue

Use the Jira MCP tools to create the issue:

```
Project: APP
Issue Type: Bug
Summary: [Extracted title]
Description: 
  *Reported via*: #qa Slack channel
  *Reporter*: [Slack user who posted]
  
  *Steps to Reproduce:*
  [Extracted steps]
  
  *Expected Behavior:*
  [Extracted expected]
  
  *Actual Behavior:*
  [Extracted actual]
  
  *Environment:*
  [Extracted environment info]

Priority: [Mapped from severity]
Labels: qa-reported, slack-automation
```

Attach the screenshot to the Jira issue if possible.

### 3. Send DM Notification

Send a direct message to Omer (U0A967EC6R1):

```
New bug filed from #qa channel:

*Title:* [Bug title]
*Jira:* [APP-XXX link]
*Severity:* [Severity level]
*Reported by:* [Slack username]

[Brief 1-line summary of the bug]
```

### 4. Reply in QA Thread

Reply to the original message in #qa confirming the bug was filed:

```
Bug filed: [APP-XXX] [Bug title]
Link: https://lizo.atlassian.net/browse/APP-XXX

I've also notified the team. Thanks for reporting!
```

## Severity Mapping

| Severity | Jira Priority | Criteria |
|----------|---------------|----------|
| Critical | Highest | App crash, data loss, security issue |
| High | High | Major feature broken, no workaround |
| Medium | Medium | Feature impaired, workaround exists |
| Low | Low | Minor issue, cosmetic, edge case |

## Manual Invocation

You can manually trigger this skill by saying:
- "Process the latest bug from #qa"
- "Check #qa for new bug reports"
- "File a bug from this QA message: [message link]"

## Notes

- This skill files bugs **automatically without confirmation** since it's designed for automation
- Screenshots are analyzed using vision capabilities to extract context
- If information is missing, make reasonable assumptions and note them in the Jira description
