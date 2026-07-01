# 🛡 AD User Lifecycle Automation & Reporting

A production-ready system for automating expired Active Directory account handling and generating centralized reports.

---

## 🧠 Overview

This project demonstrates a real-world approach to managing the **user lifecycle in Active Directory**.

It combines:

- ✅ PowerShell automation (account processing)
- ✅ Python reporting (email summaries and analytics)

The goal is to automate repetitive administrative tasks and provide visibility through structured reports.

---

## 🏗️ Architecture

```
        +----------------------------+
        | Active Directory (AD)      |
        | - Users with expiration    |
        +-------------+--------------+
                      |
                      v
        +----------------------------+
        | PowerShell Automation      |
        | - Disable expired users    |
        | - Remove from groups       |
        | - Move to OU               |
        | - Generate CSV             |
        +-------------+--------------+
                      |
                      v
        +----------------------------+
        | CSV Output                 |
        | DisabledUsers_YYYY-MM.csv  |
        +-------------+--------------+
                      |
                      v
        +----------------------------+
        | Python Reporting           |
        | - Read CSV                 |
        | - Build summary            |
        | - Send email               |
        +----------------------------+
```

---

## ⚙️ How It Works

### 1. Account Expiration
User accounts are assigned an expiration date in Active Directory.

---

### 2. PowerShell Automation
The script performs:

- Disable user account
- Remove user from groups
- Clear attributes
- Move to DisabledUsers OU
- Generate CSV report

---

### 3. Python Reporting
The script:

- Reads CSV file
- Generates summaries:
  - By date
  - Status (Success / Failed)
  - Error messages
- Sends HTML email report

---

## ⏱️ Scheduling (Production Setup)

### Task Scheduler Configuration

- Run on Domain Controller
- Trigger: Every 12 hours
- Action: Execute .bat file

---

### Batch File Example

```bat
powershell.exe -ExecutionPolicy Bypass -File "C:\Scripts\AdDisabledUsers.ps1"
```

This ensures:

- Automated execution
- Execution policy bypass
- No manual interaction required

---

## 🖥️ Project Structure

```
ad-user-automation/
│
├── automation/
│   └── disable-expired-users.ps1
│
├── reporting/
│   └── report-mail.py
│
├── data/
│
├── config.json
│
├── README.md
└── .gitignore
```

---

## 🚀 How to Run

1. Place a CSV file into the `data/` folder (or configure a custom path in `config.json`)

2. Run:

```bash
python reporting/report-mail.py
```

---

## ⚙️ Configuration

The system uses a configuration file and environment variables.

### 1. config.json

Example:

```json
{
  "csv_folder": "./data",
  "smtp_server": "smtp.example.com",
  "smtp_port": 587,
  "smtp_username": "user@example.com",
  "sender": "report@example.com",
  "receiver": "admin@example.com"
}
```

---

### 2. Environment Variables

Sensitive data is not stored in config files.

```bash
SMTP_PASSWORD=your_password
```

---

## 📋 Logging

The reporting script writes logs to:

```
app.log
```

Logs include:

- Script start
- CSV file processing
- Email sending status
- Errors and failures

---

## 📊 Features

- Automated AD cleanup
- CSV reporting
- Email reporting
- Error tracking

---

## 🔐 Security

- No credentials stored in code
- Sensitive data handled via environment variables
- CSV and logs excluded using `.gitignore`

---

## 💼 Use Case

- AD lifecycle management
- Security compliance
- Automation of admin tasks

---

## 🛠️ Tech Stack

- PowerShell
- Python
- Active Directory

---

## 👨‍💻 Author

Nikola Miščević
