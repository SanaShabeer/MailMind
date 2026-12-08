
import json
import re
import os
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from html import unescape

from gmail_service import connect_gmail, fetch_emails


DATA_FILE = "emails.json"
USE_GMAIL = True

_EMAIL_CACHE = None


# -----------------------------------------
# EMAIL CLEANING
# -----------------------------------------

def clean_email_body(body, max_chars=700):
    body = re.sub(r"<[^>]+>", " ", body or "")
    body = unescape(body)

    body = re.split(
        r"\nOn .*wrote:|-----Original Message-----|From:",
        body,
        maxsplit=1
    )[0]

    body = body.split("\n--\n")[0]
    body = re.sub(r"\s+", " ", body).strip()

    return body[:max_chars]


# -----------------------------------------
# DATE NORMALIZATION
# -----------------------------------------

def normalize_date(value):
    if not value:
        return date.today().isoformat()

    try:
        return datetime.fromisoformat(
            str(value)[:10]
        ).date().isoformat()
    except ValueError:
        pass

    try:
        return parsedate_to_datetime(value).date().isoformat()
    except Exception:
        return date.today().isoformat()


# -----------------------------------------
# LOAD EMAILS
# -----------------------------------------

def load_emails():
    global _EMAIL_CACHE

    if _EMAIL_CACHE is not None:
        return _EMAIL_CACHE

    if USE_GMAIL:
        try:
            service = connect_gmail()
            gmail_emails = fetch_emails(
                service,
                max_results=50
            )

            emails = []

            for index, email in enumerate(gmail_emails, start=1):
                emails.append({
                    "id": index,
                    "gmail_id": email.get("id"),
                    "sender": email.get("sender", "Unknown"),
                    "subject": email.get("subject", "No Subject"),
                    "date": normalize_date(email.get("date")),
                    "body": email.get("body", "")
                })

            if emails:
                _EMAIL_CACHE = emails
                return _EMAIL_CACHE

        except Exception as error:
            print("Gmail connection failed:", error)
            print("Loading sample emails instead.")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        _EMAIL_CACHE = json.load(file)

    return _EMAIL_CACHE


# -----------------------------------------
# REFRESH EMAILS
# -----------------------------------------

def refresh_emails():
    global _EMAIL_CACHE

    _EMAIL_CACHE = None

    return load_emails()


# -----------------------------------------
# GET ONE EMAIL
# -----------------------------------------

def get_email(email_id):
    emails = load_emails()

    for email in emails:
        if str(email.get("id")) == str(email_id):
            return email

    return {
        "error": f"Email with ID {email_id} not found."
    }


# -----------------------------------------
# LIST EMAILS
# -----------------------------------------

def list_emails(category=None):
    emails = load_emails()

    results = []

    for email in emails[:25]:

        result = {
            key: value
            for key, value in email.items()
            if not key.startswith("expected_")
        }

        if "body" in result:
            result["body"] = clean_email_body(
                result["body"],
                700
            )

        if category:
            classification = classify_email(email["id"])

            if classification["category"].lower() != category.lower():
                continue

            result["category"] = classification["category"]

        results.append(result)

    return results


# -----------------------------------------
# FIND DEADLINES
# -----------------------------------------

def find_deadlines(email_id):
    email = get_email(email_id)

    if "error" in email:
        return email

    text = (
        email.get("subject", "")
        + " "
        + email.get("body", "")
    )

    patterns = [
        r"\b(?:by|due(?:\s+date)?[:\s]+)\s*"
        r"([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})",

        r"\b(?:by|due(?:\s+date)?[:\s]+)\s*"
        r"(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})",

        r"\b(?:by|due(?:\s+date)?[:\s]+)\s*"
        r"(\d{4}-\d{2}-\d{2})"
    ]

    deadlines = []

    for pattern in patterns:
        matches = re.finditer(
            pattern,
            text,
            re.IGNORECASE
        )

        for match in matches:
            raw_date = match.group(1).strip()
            parsed = None

            for fmt in [
                "%B %d, %Y",
                "%B %d %Y",
                "%d %B %Y",
                "%Y-%m-%d"
            ]:
                try:
                    parsed = datetime.strptime(
                        raw_date,
                        fmt
                    ).date()
                    break
                except ValueError:
                    continue

            if parsed:
                item = {
                    "date": parsed.isoformat(),
                    "text": match.group(0)
                }

                if item not in deadlines:
                    deadlines.append(item)

    return {
        "email_id": email_id,
        "deadlines": deadlines
    }


# -----------------------------------------
# EMAIL CLASSIFICATION
# -----------------------------------------

def classify_email(email_id):
    email = get_email(email_id)

    if "error" in email:
        return email

    sender = email.get("sender", "").lower()

    text = (
        sender + " "
        + email.get("subject", "") + " "
        + email.get("body", "")
    ).lower()

    # CATEGORY CLASSIFICATION

    spam_words = [
        "bank details",
        "verify your password",
        "you have won",
        "claim your prize",
        "permanently deleted"
    ]

    promo_pattern = (
        r"\b(discounts?|sale|offers?|off|"
        r"subscribe|newsletter|membership)\b"
    )

    personal_domains = [
        "gmail.com",
        "yahoo.com",
        "outlook.com"
    ]

    if any(word in text for word in spam_words):
        category = "Spam"

    elif re.search(promo_pattern, text):
        category = "Promotions"

    elif any(domain in sender for domain in personal_domains):
        category = "Personal"

    else:
        category = "Work"

    # URGENCY CLASSIFICATION

    urgent_keywords = [
        "urgent",
        "urgently",
        "immediate",
        "immediately",
        "asap",
        "action required",
        "urgent response",
        "respond immediately",
        "critical",
        "emergency"
    ]

    medium_keywords = [
        "important",
        "priority",
        "deadline",
        "due today",
        "overdue",
        "final reminder",
        "time sensitive"
    ]

    if category in ["Spam", "Promotions"]:
        urgency = "Low"

    elif any(word in text for word in urgent_keywords):
        urgency = "High"

    elif any(word in text for word in medium_keywords):
        urgency = "Medium"

    else:
        deadline_result = find_deadlines(email_id)

        if deadline_result["deadlines"]:
            deadline_date = date.fromisoformat(
                deadline_result["deadlines"][0]["date"]
            )

            days_left = (
                deadline_date - date.today()
            ).days

            if days_left <= 1:
                urgency = "High"

            elif days_left <= 5:
                urgency = "Medium"

            else:
                urgency = "Low"

        else:
            urgency = "Low"

    # REPLY DETECTION

    reply_phrases = [
        "please confirm your availability",
        "please confirm",
        "please let me know if you will be joining",
        "let me know if you are available",
        "let me know if you're available",
        "let me know if you are free",
        "let me know if you're free",
        "please respond",
        "share your feedback",
        "could you confirm",
        "looking forward to your response",
        "urgent response required",
        "awaiting your response",
        "kindly respond"
    ]

    no_reply_phrases = [
        "no response is necessary",
        "no action is required",
        "no response required"
    ]

    reply_needed = (
        any(phrase in text for phrase in reply_phrases)
        and not any(
            phrase in text
            for phrase in no_reply_phrases
        )
    )

    return {
        "email_id": email_id,
        "category": category,
        "urgency": urgency,
        "reply_needed": reply_needed
    }


# -----------------------------------------
# DRAFT REPLY
# -----------------------------------------

def draft_reply(email_id):
    email = get_email(email_id)

    if "error" in email:
        return email

    sender = email.get("sender", "there")

    return {
        "email_id": email_id,
        "draft": (
            f"Hi {sender},\n\n"
            "Thank you for your email. "
            "I have received your message "
            "and will get back to you shortly.\n\n"
            "Best regards"
        ),
        "status": "Draft only - not sent"
    }
