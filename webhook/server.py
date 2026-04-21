import os
import json
import anthropic
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
JIRA_API_TOKEN = os.environ["JIRA_API_TOKEN"]
JIRA_EMAIL = os.environ["JIRA_EMAIL"]
JIRA_DOMAIN = "lizo.atlassian.net"
JIRA_PROJECT = "APP"
NOTIFY_USER_ID = "U0A967EC6R1"

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def create_jira_ticket(summary, description, priority="Medium"):
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue"
    auth = (JIRA_EMAIL, JIRA_API_TOKEN)
    payload = {
        "fields": {
            "project": {"key": JIRA_PROJECT},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}]
            },
            "issuetype": {"name": "Bug"},
            "priority": {"name": priority},
            "labels": ["qa-reported", "slack-automation"]
        }
    }
    resp = requests.post(url, json=payload, auth=auth, headers={"Content-Type": "application/json"})
    resp.raise_for_status()
    return resp.json()["key"]


def send_slack_dm(user_id, message):
    url = "https://slack.com/api/chat.postMessage"
    headers = {"Authorization": f"Bearer {SLACK_BOT_TOKEN}", "Content-Type": "application/json"}
    payload = {"channel": user_id, "text": message}
    requests.post(url, json=payload, headers=headers)


def send_slack_reply(channel, thread_ts, message):
    url = "https://slack.com/api/chat.postMessage"
    headers = {"Authorization": f"Bearer {SLACK_BOT_TOKEN}", "Content-Type": "application/json"}
    payload = {"channel": channel, "thread_ts": thread_ts, "text": message}
    requests.post(url, json=payload, headers=headers)


@app.route("/webhook/qa-bug", methods=["POST"])
def handle_bug_report():
    data = request.json or {}
    reporter = data.get("reporter", "Unknown")
    message_text = data.get("message_text", "")
    channel_id = data.get("channel_id", "C0A65KQUPRB")
    thread_ts = data.get("thread_ts", "")

    prompt = f"""You are a QA bug triage assistant. Analyze this bug report and extract structured information.

Reporter: {reporter}
Message: {message_text}

Return a JSON object with these fields:
- summary: short bug title (max 100 chars)
- description: full bug description with steps to reproduce if available
- priority: one of "Highest", "High", "Medium", "Low"

Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )

    try:
        bug_info = json.loads(response.content[0].text)
    except Exception:
        bug_info = {
            "summary": message_text[:100],
            "description": f"Reported by {reporter} in #qa:\n\n{message_text}",
            "priority": "Medium"
        }

    full_description = (
        f"Reported via: #qa Slack channel\n"
        f"Reporter: {reporter}\n\n"
        f"{bug_info['description']}"
    )

    jira_key = create_jira_ticket(bug_info["summary"], full_description, bug_info["priority"])
    jira_url = f"https://{JIRA_DOMAIN}/browse/{jira_key}"

    send_slack_dm(
        NOTIFY_USER_ID,
        f"New bug filed from #qa:\n\n*{jira_key}*: {bug_info['summary']}\n"
        f"Priority: {bug_info['priority']} | Reporter: {reporter}\n{jira_url}"
    )

    if thread_ts:
        send_slack_reply(
            channel_id,
            thread_ts,
            f"Bug filed: *{jira_key}* — {bug_info['summary']}\n{jira_url}"
        )

    return jsonify({"ok": True, "jira_key": jira_key})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))
