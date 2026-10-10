"""Send Zettelkasten card suggestions to self (v2, 2026-07-07).

Why not Microsoft Graph: personal accounts get 403 ErrorAccessDenied on
/me/sendMail through the Graph PowerShell client (Mail.Send is not
pre-authorized for consumer accounts), and personal Azure app registrations
are deprecated. Both verified 2026-07-07.

Instead: Gmail SMTP, using the app password already stored for mailbridge in
Windows Credential Manager (service "mailbridge", account "gmail-main"),
sending from the Gmail address to Tim's Outlook inbox.

Run with the mailbridge venv python (it has keyring installed):
  %USERPROFILE%\\Projects\\mailbridge\\.venv\\Scripts\\python.exe send_email.py --subject "..." --body "..."
"""

import argparse
import json
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

import keyring

MAILBRIDGE_CONFIG = Path.home() / "Projects" / "mailbridge" / "accounts.json"
FROM_ACCOUNT = "gmail-main"
DEFAULT_TO = "timothy.prosser@outlook.com"
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465


def main():
    parser = argparse.ArgumentParser(description="Send Zettelkasten suggestion email")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--body", required=True)
    parser.add_argument("--to", default=DEFAULT_TO)
    args = parser.parse_args()

    accounts = json.loads(MAILBRIDGE_CONFIG.read_text(encoding="utf-8"))["accounts"]
    from_addr = accounts[FROM_ACCOUNT]["address"]
    password = keyring.get_password("mailbridge", FROM_ACCOUNT)
    if not password:
        sys.exit(f"No app password stored for '{FROM_ACCOUNT}' in Windows Credential Manager.")

    msg = EmailMessage()
    msg["Subject"] = args.subject
    msg["From"] = from_addr
    msg["To"] = args.to
    msg.set_content(args.body)

    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.login(from_addr, password)
        smtp.send_message(msg)
    print(f"Email sent from {from_addr} to {args.to}: {args.subject}")


if __name__ == "__main__":
    main()
