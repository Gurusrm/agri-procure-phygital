# 🛡️ Campus QR-Powered Lost & Found System

A comprehensive, secure, and easy-to-use web application explicitly designed for campus environments to streamline the process of reporting, viewing, and claiming lost items using QR code technology.

## 📖 Overview
The system bridges the gap between students who have lost something and the security/campus administration who recover lost items. When a student reports an item, they include "Secret Marks" that are hidden from the public feed. A unique QR code is generated. Once the item is spotted, the student presents the QR code to the Admin/Security desk, who scans it to verify the secret marks and securely return the item.

---

## ✨ Comprehensive Features

### 🎓 For Students
* **Item Reporting:** Report lost items by specifying the category, a public description, and private "Secret Identification Marks."
* **QR Code Generation:** Each submitted lost item ticket auto-generates a unique QR code.
* **Public Feed (`/feed`):** A real-time, global feed of lost items. Sensitive details (secret marks) are completely hidden from this view to prevent false claims.

### 👮 For Admin & Security
* **Secure Login:** Protected by an admin password (default: `admin123`) and Flask session management.
* **Admin Dashboard (`/admin/dashboard`):** A centralized hub for security to manage ongoing processes.
* **QR Code Verification (`/verify/<id>`):** Security teams can scan the student's QR code. This private view reveals the "Secret Marks" to physically verify the item before handing it over.
* **Ticket Resolution (`/close/<id>`):** Admins log the details of who claimed the item (Name/ID) and any additional notes, switching the ticket status from `Lost` to `Resolved`.
* **Claimed Items History (`/admin/claimed_items`):** A historical log of all successfully resolved and claimed items.

---

## 🛠️ Technology Stack
* **Backend:** Python + Flask
* **Database:** SQLite (managed via SQLAlchemy ORM)
* **Frontend:** HTML5, CSS3, Tailwind CSS (via local or CDN styling)
* **QR Generation:** Python `qrcode` library combined with `Pillow (PIL)` for image processing.
* **Security:** Base Flask sessions integrated with a securely generated hex key. Local testing uses Adhoc SSL contexts (`https`) to ensure camera accessibility on external devices.

---

## 📂 Project Structure
```text
lost and foound/
├── app.py                 # Main Flask application logic, configuration, and routing
├── utils.py               # Utility scripts including the QR generation logic
├── requirements.txt       # Python dependency list
├── lost_and_found.db      # SQLite auto-generated database (created upon launch)
├── static/
│   └── qr_codes/          # Auto-generated directory containing ticket QR code PNGs
└── templates/
    ├── index.html         # Landing page
    ├── login.html         # Admin authentication view
    ├── report.html        # Form to submit lost items
    ├── ticket.html        # Confirmation page showing the generated QR code
    ├── feed.html          # Public directory of active "Lost" items
    ├── verify.html        # Admin-only view to verify "Secret marks"
    ├── admin_dashboard.html
    └── claimed_items.html # Admin log of resolved tickets
```

---

## 🚀 Installation & Setup Guide

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system. 

### 2. Install Dependencies
Open your terminal inside the project directory and run:
```bash
# Optional: It is recommended to create a virtual environment first
python -m venv venv
# Activate the virtual environment:
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate

# Install the required packages
pip install -r requirements.txt
```

### 3. Start the Application
Execute the main application file:
```bash
python app.py
```
*Note: The script automatically creates the `lost_and_found.db` file and the `static/qr_codes/` directory if they do not exist.*

### 4. Access the Platform
Due to local network scanning requirements, the application hosts an adhoc SSL context. 
* Open your browser and navigate to the IP address printed in your terminal (e.g., **`https://127.0.0.1:5000`** or your local network IP address).
* **Important:** Your browser may show a "Your connection is not private" warning because it uses a locally generated self-signed SSL certificate. Simply click "Advanced" and "Proceed" to access the application.

---

## 🔑 Default Credentials
* **Admin Password:** `admin123`
*(Note: To change the password, modify the `ADMIN_PASSWORD` variable located at the top of `app.py`)*

---

## 📋 Complete Usage Workflow

1. **Reporting a Loss (Student)**
   * A student visits the portal and goes to **Report Lost Item**.
   * They fill out the item's category and description, plus private "Secret Marks" (e.g., "A scratch near the screen").
   * Upon submitting, a ticket is created and the student is issued a unique **QR Code**.

2. **Monitoring the Feed (Public)**
   * Anyone can visit the **Public Feed** to see what has been reported lost. The Secret Marks are hidden, leaving only general descriptions.

3. **Verifying & Returning (Admin)**
   * When an item is found, it is brought to Security. 
   * The student with the corresponding QR code arrives to claim it.
   * Security accesses the Admin log in, and scans the student's QR code (which maps to the `/verify/<id>` endpoint).
   * Security matches the physical item against the revealed "Secret Marks" on their screen.
   * Upon successful verification, Security clicks "Close Ticket", enters the claiming student's name/ID, and adds final notes. The item is now permanently recorded as "Resolved".
