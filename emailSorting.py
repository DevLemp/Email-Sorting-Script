import imaplib
import email
from email.header import decode_header

# ------------------------------
# 1. CONNECT TO EMAIL SERVER
# ------------------------------
IMAP_SERVER = "imap.gmail.com"        # For Gmail; change if needed
EMAIL_USER = "your-email@gmail.com"    # Your email
EMAIL_PASS = "your-app-password"       # Your app password

# Connect to IMAP
mail = imaplib.IMAP4_SSL(IMAP_SERVER)

# Login
mail.login(EMAIL_USER, EMAIL_PASS)

# ------------------------------
# 2. SELECT THE MAILBOX
# ------------------------------
mail.select("inbox")   # Only read inbox

# ------------------------------
# 3. SEARCH FOR EMAILS TO SORT
# ------------------------------
# Search for all UNREAD emails
status, messages = mail.search(None, 'UNSEEN')
email_ids = messages[0].split()

# ------------------------------
# 4. DEFINE SORTING RULES
# ------------------------------
SORTING_RULES = {
    "Finance": ["invoice", "receipt", "payment"],
    "Work": ["project", "deadline", "meeting"],
    "Social": ["instagram", "facebook", "twitter"],
    "Promotions": ["sale", "offer", "discount"],
}

# Ensure folders exist (ignore if already exist)
for folder in SORTING_RULES.keys():
    try:
        mail.create(folder)
    except:
        pass  # Already exists

# ------------------------------
# 5. PROCESS EACH EMAIL
# ------------------------------
for e_id in email_ids:
    # Fetch the email by ID
    res, msg = mail.fetch(e_id, "(RFC822)")
    raw_email = msg[0][1]

    # Parse email
    msg_obj = email.message_from_bytes(raw_email)

    # Decode subject safely
    subject, encoding = decode_header(msg_obj["Subject"])[0]
    if isinstance(subject, bytes):
        subject = subject.decode(encoding or "utf-8", errors="ignore")

    sender = msg_obj.get("From")

    # Lowercase text for easy matching
    text_to_search = f"{subject} {sender}".lower()

    # ------------------------------
    # 6. APPLY THE RULES
    # ------------------------------
    moved = False
    for folder, keywords in SORTING_RULES.items():
        if any(word in text_to_search for word in keywords):
            # Move the email to the folder
            mail.store(e_id, '+X-GM-LABELS', folder)
            mail.store(e_id, '+FLAGS', '\\Deleted')
            moved = True
            print(f"Moved email '{subject}' → {folder}")
            break

    # Default folder (optional)
    if not moved:
        print(f"No match for '{subject}' — left in inbox.")

# ------------------------------
# 7. CLEANUP
# ------------------------------
mail.expunge()
mail.logout()

print("Email sorting complete.")
