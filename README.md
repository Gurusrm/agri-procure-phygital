# AgriProcure: Decentralized Offline-First Procurement Ecosystem 🌾

**AgriProcure** is a blockchain-based agricultural procurement platform designed to bridge the digital divide. It connects offline farmers (via **USSD/GSM**) directly to government and private buyers, ensuring transparent pricing, immutable quality verification, and instant payments via **Smart Contracts**.

---

## 🌍 The Core Problem & Solution

*   **The Problem:** Small farmers in remote areas often lack internet access and smartphones, excluding them from digital marketplaces. They depend on middlemen who exploit this lack of information, leading to unfair pricing.
*   **The Solution:** A "Phygital" (Physical + Digital) bridge.
    1.  **Offline Access:** Farmers use simple feature phones ("Dumb Phones") to list produce via **USSD (Unstructured Supplementary Service Data)**.
    2.  **Trustless Trade:** All bids and payments are locked in **Blockchain Escrows** (Ethereum/Polygon).
    3.  **Immutable Logic:** No human intervention in payment release; it’s automated by code.

---

## 🚀 Key Features Built

### 1. 📞 Multi-Language USSD Interface (Offline)
*   **Technology:** GSM Standard Protocol (Works on Nokia 1100).
*   **Features:**
    *   **No Internet Required:** Works purely on telecom signaling.
    *   **Vernacular Support:** Fully localized in **English, Tamil (தமிழ்), and Hindi (हिंदी)**.
    *   **Action:** Farmers can Check Status, Deposit Crops, and View Wallet Balance by dialing a code (`*384*105#`).

### 2. 🛡️ Blockchain Escrow & Smart Contracts
*   **Contract:** `AgriProcure.sol`
*   **Logic:**
    *   **Deposit:** Officer verifies crop -> Mints "Batch Token" on chain.
    *   **Escrow:** Buyer deposits funds -> Smart Contract locks encryption.
    *   **Release:** Upon "Delivery Confirmation", funds move *automatically* to the Farmer's wallet.

### 3. 🚓 Secure Role-Based Dashboards (Web PWA)
*   **Officer Portal:** Secured with password authentication (`admin123`) for physical verification and digital signing.
*   **Buyer/Vendor Portal:** For placing bids and confirming delivery.
*   **Auditor Dashboard:** For oversight, dispute resolution, and regulatory compliance checks.
*   **Tech:** Next.js 14, Tailwind CSS, Framer Motion. 
*   **Aesthetics:** Vibrant agricultural Earth/Green theme to provide a professional, trustworthy user experience.

### 4. 🌌 Content Hash (IPFS Integration)
*   **Digital Certificates:** Officer verification creates a JSON Manifest.
*   **Immutability:** Documents are hashed (SHA-256) and stored locally or on **IPFS**, generating a `CID`.

---

## 🏗️ System Architecture

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Connectivity** | **USSD / GSM** | Connects offline farmers to the cloud via Telecom Gateways. |
| **Backend Logic** | **Python (FastAPI)** | Handles USSD Session State, Language Translation, and IPFS Hashing. |
| **Trust Layer** | **Hardhat / Solidity** | The Source of Truth. Holds funds and logic. |
| **Frontend** | **Next.js 14** | Responsive Web Interface for Officers, Buyers & Auditors. |

---

## 🛠️ Setup & Run

Running this system requires starting three separate services. Open 3 Terminal Windows from the project root:

### 1. Backend (USSD & AI Logic)
*Must run on Port 8001.*
```bash
cd ai
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

### 2. Frontend (Dashboards)
*Runs on Port 3000.*
```bash
cd web
npm install
npm run dev
```

### 3. Blockchain (Local Node)
*Runs on Port 8545.*
```bash
cd chain
npm install
npx hardhat node
```

### 📱 Testing the Mobile Simulator
Once all servers are running, access the simulated Dumb Phone interface at:
`http://localhost:3000/ussd-simulator`

Dial `*384*105#` to begin a session and see it reflect live on the Officer Dashboard!

---

## 🔮 Future Roadmap
*   **ZKP (Zero-Knowledge Proofs):** Verify farmer land ownership without revealing personal identity.
*   **IoT Integration:** Direct weight scale integration via Bluetooth to the USSD session.
*   **DeFi Lending:** Use "Committed Crop" tokens as collateral for micro-loans.
