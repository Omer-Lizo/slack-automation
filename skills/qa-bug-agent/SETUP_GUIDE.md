# QA Bug Agent - Slack Workflow Setup Guide

This guide explains how to set up the Slack Workflow that triggers the QA Bug Agent when someone posts a bug report with an image in the #qa channel.

## Prerequisites

- Admin or Workflow Builder access in your Slack workspace
- Claude for Slack installed (recommended) OR external webhook endpoint
- The qa-bug-agent skill installed in Claude

## Option A: Using Claude for Slack (Recommended)

If your workspace has Claude for Slack installed, this is the simplest approach.

### Step 1: Create a New Workflow

1. Open Slack and click on **Automations** in the sidebar (or go to **Tools** > **Workflow Builder**)
2. Click **+ New Workflow**
3. Select **From a template** > **Start from scratch**

### Step 2: Set the Trigger

1. Choose **When a message is posted to a channel**
2. Configure the trigger:
   - **Channel**: Select `#qa` (ID: C0A65KQUPRB)
   - **Posted by**: Anyone
   - **Contains**: (leave empty to catch all messages)
3. Click **Save**

### Step 3: Add a Condition (Optional but Recommended)

1. Click **+ Add Step** > **Conditional**
2. Set condition: **Message has files/attachments** = **True**
3. This ensures the workflow only triggers for messages with images

### Step 4: Add Claude Step

1. Inside the conditional branch, click **+ Add Step**
2. Search for **Claude** or **Send to Claude**
3. Configure the Claude step:
   - **Message to Claude**: 
     ```
     Process this bug report from #qa channel:
     
     Reporter: {person who posted}
     Message: {message text}
     Channel: #qa
     Timestamp: {message timestamp}
     
     Please analyze the attached screenshot, create a Jira issue in the APP project, send me a DM notification, and reply in the thread confirming the bug was filed.
     ```
   - **Include attachments**: Yes
   - **Respond in thread**: Yes

### Step 5: Publish the Workflow

1. Click **Publish**
2. Name it "QA Bug Reporter"
3. The workflow is now active

---

## Option B: Using Webhooks + External Service

If you don't have Claude for Slack, you can use webhooks with an external service.

### Architecture

```
Slack Workflow → Webhook → Your Server → Claude API → Slack API
                                ↓
                            Jira API
```

### Step 1: Set Up Your Server

Create a simple server that:
1. Receives webhook POST from Slack
2. Calls Claude API with the bug report + image
3. Uses Claude's response to create Jira ticket
4. Posts back to Slack

Example endpoint structure:
```
POST /webhook/qa-bug
Body: { message, user, attachments, channel, timestamp }
```

### Step 2: Create Slack Workflow with Webhook

1. Create workflow as in Option A (Steps 1-3)
2. Instead of Claude step, add **Send a webhook**
3. Configure:
   - **URL**: Your server endpoint
   - **Method**: POST
   - **Body**: Include message variables

### Step 3: Handle the Response

Your server should:
1. Download the image attachment
2. Call Claude API with vision capabilities
3. Parse Claude's response for Jira ticket details
4. Create Jira ticket via Jira API
5. Post confirmation back to Slack thread
6. Send DM to Omer

---

## Testing the Setup

### Test 1: Post a Test Bug

1. Go to #qa channel
2. Post a message with a screenshot:
   ```
   Bug: Login button not working on mobile
   
   Steps:
   1. Open app on iPhone
   2. Tap login button
   3. Nothing happens
   
   Expected: Should open login form
   ```
3. Attach a screenshot

### Test 2: Verify Results

Check that:
- [ ] Jira ticket was created in APP project
- [ ] Omer received a DM notification
- [ ] Bot replied in the #qa thread with ticket link

---

## Troubleshooting

### Workflow not triggering
- Verify the workflow is published and active
- Check that the trigger channel is correct (#qa)
- Ensure the message includes an attachment

### Claude not responding
- Check Claude for Slack is properly installed
- Verify the skill is loaded in Claude's configuration
- Check Slack app permissions

### Jira ticket not created
- Verify Jira MCP tools are configured
- Check Jira project key is correct (APP)
- Ensure API credentials have create issue permissions

### DM not received
- Verify user ID is correct (U0A967EC6R1)
- Check Slack bot has DM permissions

---

## Channel & User IDs Reference

| Item | ID |
|------|-----|
| #qa channel | C0A65KQUPRB |
| Omer (notifications) | U0A967EC6R1 |
| Jira Project | APP |
| Jira Instance | lizo.atlassian.net |
