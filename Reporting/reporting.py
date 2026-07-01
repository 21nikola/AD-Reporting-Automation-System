import os
import glob
import json
import logging
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

# =========================
# LOGGING
# =========================
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logging.info("Script started")

# =========================
# LOAD CONFIG
# =========================
try:
    with open("config.json") as f:
        config = json.load(f)
except Exception as e:
    logging.error(f"Error loading config.json: {e}")
    exit()

CSV_FOLDER = config["csv_folder"]

SMTP_SERVER = config["smtp_server"]
SMTP_PORT = config["smtp_port"]
SMTP_USERNAME = config["smtp_username"]
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")  # ✅ sensitive

SENDER = config["sender"]
RECEIVER = config["receiver"]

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
            # Ako CSV koristi TAB promeni u sep="\t"
            return pd.read_csv(path, sep=",")
        return pd.DataFrame()
    except Exception as e:
        logging.error(f"Error reading CSV: {e}")
        return pd.DataFrame()


# =========================
# LOAD DATA
# =========================
latest_file = get_latest_csv(CSV_FOLDER)

if not latest_file:
    logging.error("No CSV file found.")
    exit()

logging.info(f"Loaded CSV file: {latest_file}")

df = safe_read_csv(latest_file)

if df.empty:
    logging.warning("CSV file is empty.")
    exit()

# =========================
# PROCESS DATA
# =========================
if "ExpirationDate" in df.columns:
    df["ExpirationDate"] = pd.to_datetime(df["ExpirationDate"], errors="coerce")

# Summary by date
date_table = ""
if "ExpirationDate" in df.columns:
    date_summary = (
        df.groupby(df["ExpirationDate"].dt.date)
        .size()
        .reset_index(name="DisabledUsers")
    )

    total = date_summary["DisabledUsers"].sum()
    date_summary.loc[len(date_summary)] = ["Total", total]

    date_table = date_summary.to_html(index=False, border=1)

# Status summary
status_table = ""
if "Status" in df.columns:
    status_summary = df.groupby("Status").size().reset_index(name="Count")
    status_table = status_summary.to_html(index=False, border=1)

# Error summary
error_table = ""
if "ErrorMessage" in df.columns:
    errors = df[df["ErrorMessage"].notna() & (df["ErrorMessage"] != "")]
    if not errors.empty:
        top_errors = (
            errors.groupby("ErrorMessage")
            .size()
            .reset_index(name="Count")
            .sort_values(by="Count", ascending=False)
            .head(5)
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

<h3>Top errors</h3>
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

# Attach CSV
try:
    with open(latest_file, "rb") as f:
        part = MIMEApplication(f.read(), Name=os.path.basename(latest_file))
        part["Content-Disposition"] = f'attachment; filename="{os.path.basename(latest_file)}"'
        msg.attach(part)
except Exception as e:
    logging.error(f"Error attaching file: {e}")

# Send email
try:
    logging.info("Sending email...")

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()

    if SMTP_USERNAME and SMTP_PASSWORD:
        server.login(SMTP_USERNAME, SMTP_PASSWORD)

    server.sendmail(SENDER, RECEIVER, msg.as_string())
    server.quit()

    logging.info("✅ Email sent successfully")

except Exception as e:
    logging.error(f"❌ Error sending email: {e}")