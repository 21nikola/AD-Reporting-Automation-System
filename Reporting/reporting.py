import os
import glob
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

# =========================
# CONFIG (generic)
# =========================
CSV_FOLDER = os.getenv("CSV_FOLDER", "./data")

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.example.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

SENDER = os.getenv("SENDER", "report@example.com")
RECEIVER = os.getenv("RECEIVER", "admin@example.com")

# =========================
# HELPERS
# =========================
def get_latest_csv(folder):
    files = glob.glob(os.path.join(folder, "DisabledUsers_*.csv"))
    files.sort()
    return files[-1] if files else None


def safe_read_csv(path):
    try:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return pd.read_csv(path, sep=",")  # promeni u "\t" ako koristiš TAB
        return pd.DataFrame()
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return pd.DataFrame()


# =========================
# LOAD DATA
# =========================
latest_file = get_latest_csv(CSV_FOLDER)

if not latest_file:
    print("No CSV file found.")
    exit()

df = safe_read_csv(latest_file)

if df.empty:
    print("CSV is empty.")
    exit()

# =========================
# PROCESS DATA
# =========================

df["ExpirationDate"] = pd.to_datetime(df["ExpirationDate"], errors="coerce")

date_summary = (
    df.groupby(df["ExpirationDate"].dt.date)
    .size()
    .reset_index(name="DisabledUsers")
)

total = date_summary["DisabledUsers"].sum()
date_summary.loc[len(date_summary)] = ["Total", total]

date_table = date_summary.to_html(index=False, border=1)

status_table = ""
if "Status" in df.columns:
    status_summary = df.groupby("Status").size().reset_index(name="Count")
    status_table = status_summary.to_html(index=False, border=1)

error_table = ""
if "ErrorMessage" in df.columns:
    errors = df[df["ErrorMessage"].notna() & (df["ErrorMessage"] != "")]
    if not errors.empty:
        top_errors = (
            errors.groupby("ErrorMessage")
            .size()
            .reset_index(name="Count")
            .sort_values(by="Count", ascending=False)
        )
        error_table = top_errors.to_html(index=False, border=1)

# =========================
# EMAIL BODY
# =========================
body = f"""
<html>
<body>

<h2>AD Disabled Users Report</h2>

<h3>Summary by date</h3>
{date_table}

<h3>Status summary</h3>
{status_table}

<h3>Errors</h3>
{error_table}

<p>Source file: {os.path.basename(latest_file)}</p>

</body>
</html>
"""

# =========================
# SEND EMAIL
# =========================
msg = MIMEMultipart()
msg["From"] = SENDER
msg["To"] = RECEIVER
msg["Subject"] = "AD Disabled Users Report"

msg.attach(MIMEText(body, "html"))

with open(latest_file, "rb") as f:
    part = MIMEApplication(f.read(), Name=os.path.basename(latest_file))
    part["Content-Disposition"] = f'attachment; filename="{os.path.basename(latest_file)}"'
    msg.attach(part)

try:
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()

    if SMTP_USERNAME and SMTP_PASSWORD:
        server.login(SMTP_USERNAME, SMTP_PASSWORD)

    server.sendmail(SENDER, RECEIVER, msg.as_string())
    server.quit()

    print("Email sent successfully")

except Exception as e:
    print("Error sending email:", e)