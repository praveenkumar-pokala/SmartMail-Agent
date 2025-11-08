# 📬 Gmail Email Agent using OpenAI

This repository shows how to build a small but powerful **email agent** that:

- Connects to your Gmail account using the **Gmail API**
- Uses **OpenAI** as the "brain" to understand natural language
- Reads and summarizes emails from your inbox
- Drafts replies that you can review and choose to send
- Runs either as a **CLI chat agent** or from a **Jupyter notebook**

The core idea is simple:

> Expose Gmail operations as *tools*, then let the model decide when to call which tool.

You stay in full control of what gets sent.

---

## 🧱 Project structure

```text
gmail_email_agent/
  README.md
  requirements.txt
  .env.example

  src/
    gmail_agent/
      __init__.py
      config.py          # OpenAI configuration
      logging_utils.py   # Basic logging setup
      gmail_client.py    # Gmail API helpers (list, read, send)
      email_agent.py     # OpenAI agent with tool calling

  main.py                # CLI entry point

  notebooks/
    01_gmail_agent_demo.ipynb   # Hands-on demo notebook
```

---

## ⚙️ Setup

### 1. Clone and install

```bash
git clone <your-repo-url>
cd gmail_email_agent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. OpenAI API key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-your-key-here
```

You can use `.env.example` as a template:

```bash
cp .env.example .env
```

### 3. Gmail API credentials

1. Go to **Google Cloud Console** and create a project.
2. Enable the **Gmail API** for that project.
3. Create OAuth 2.0 credentials of type **Desktop app**.
4. Download the `credentials.json` file and put it in the project root (next to `main.py`).
5. On first run, the app will open a browser asking you to log in and grant access.
   After that, a `token.json` file is created and used for future runs.

This example uses the `gmail.modify` scope, which allows reading and sending emails without full account control.

---

## 🚀 Run the CLI agent

From the project root (with your virtual environment active and `.env` + `credentials.json` ready):

```bash
python main.py
```

You should see:

```text
=== Gmail Email Agent ===
Type 'exit' to quit.

You:
```

Now you can chat with your email agent:

Examples you can try:

- `Show me my last 5 emails and summarise them.`
- `Read the latest email from HR and tell me what they want.`
- `Draft a polite reply to the most recent email about the project. Do not send it yet.`

The agent will decide when to call:

- `list_recent_emails`
- `get_email_body`
- and optionally `send_email` (only after your confirmation)

Whenever it wants to send an email, it will show you:

- To
- Subject
- Body

and ask:

```text
Send this email? [y/N]:
```

You remain in control.

---

## 📓 Using the Jupyter notebook

Start Jupyter:

```bash
jupyter notebook
```

Open:

- `notebooks/01_gmail_agent_demo.ipynb`

The notebook walks through:

1. Importing the Gmail helpers
2. Listing recent emails
3. Reading the body of a specific email
4. Asking the OpenAI agent to summarise your inbox

This is a gentle, interactive way to experiment before using the CLI chat agent.

---

## 🔐 Safety and privacy

- Review the Google permissions you grant. This example uses `gmail.modify`.
- Always read drafted emails before sending.
- You can easily keep the system in **draft-only mode** by removing or disabling the `send_email` call.
- Do not commit your `.env`, `credentials.json` or `token.json` to version control.

---

## 💡 Why this project exists

This repository is meant as a **hands-on, minimal pattern** for building:

- an email-aware assistant
- an OpenAI tool-calling agent
- a bridge between APIs (Gmail) and natural language interfaces

You can extend it to:

- search by keyword
- list only unread emails
- tag or label messages based on content
- integrate with calendars or task managers

Treat this as a starting point for your own **personal AI email assistant**.

---

## 📜 License

This project is provided for learning and experimentation.
Use at your own risk, and review all outgoing emails carefully.
