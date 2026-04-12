from fastapi import FastAPI, Request, Form
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import csv
from datetime import datetime
import google.generativeai as genai

# Import our new encrypted DB module
from db import SessionLocal, FarmerStateDB, UploadDB, encrypt_data, decrypt_data

# CONFIGURATION
os.environ["GOOGLE_API_KEY"] = "AIzaSyCPHZxV2xmKv5vwP2COuJ7GQ73HDDAo7o8"
GENAI_KEY = os.environ["GOOGLE_API_KEY"]

if GENAI_KEY:
    genai.configure(api_key=GENAI_KEY)
    
# Keep a Gemini model handy
model = genai.GenerativeModel('gemini-1.5-flash')

app = FastAPI(title="AgriPulse SmartTrade AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- INITIALIZE DEMO ROW IF DATABASE IS EMPTY ---
def init_db():
    db = SessionLocal()
    try:
        existing = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == "FARMER_RK_001").first()
        if not existing:
            demo_farmer = FarmerStateDB(
                farmer_id="FARMER_RK_001",
                status="BIDDING",
                verified_qty=100,
                verified_grade="A",
                ussd_timestamp="2026-02-11T09:00:00Z"
            )
            demo_farmer.set_name("Ramesh Kumar")
            demo_farmer.set_crop("Wheat")
            db.add(demo_farmer)
            db.commit()
            print("✅ Initialized SQLite Database with Demo Farmer")
    except Exception as e:
        print(f"⚠️ DB Initialization Error: {e}")
    finally:
        db.close()

init_db()

# --- AGMARKNET DATA ---
MARKET_DATA = []
try:
    with open("agmarknet_data.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            MARKET_DATA.append(row)
except: pass

def get_latest_market_rate(commodity: str):
    if not commodity: return 2200.0
    matches = [row for row in MARKET_DATA if row['Commodity'].lower() == commodity.lower()]
    if matches: return float(matches[-1]['Modal_Price'])
    return 2200.0

# --- EXISTING ENDPOINTS (REST) ---
@app.get("/")
def read_root():
    return {"status": "Active", "service": "ProcureChain AI Voice Broker (Encrypted DB Mode)"}

class PriceCheck(BaseModel):
    commodity: str
    bid_amount: float

@app.post("/check_fair_price")
async def check_price(check: PriceCheck):
    market_avg = get_latest_market_rate(check.commodity)
    diff_percent = ((check.bid_amount - market_avg) / market_avg) * 100
    status = "FAIR"
    if diff_percent > 25: status = "HIGH_ANOMALY"
    elif diff_percent < -25: status = "LOW_DISTRESS"
    return {
        "commodity": check.commodity,
        "market_avg": market_avg,
        "diff_percent": round(diff_percent, 2),
        "status": status
    }

class QRCheck(BaseModel):
    qr_data: str

@app.post("/verify_weight_qr")
async def verify_qr(check: QRCheck):
    is_valid = check.qr_data.startswith("W:")
    detected_weight = 0.0
    if is_valid:
        try: detected_weight = float(check.qr_data.split(":")[1])
        except: is_valid = False
    return {"verified": is_valid, "weight_detected": detected_weight, "device_id": "IOT-SCALE-774"}

# --- STATE SYNC ENDPOINT (WEB -> AI) ---

class StateUpdate(BaseModel):
    farmer_id: str = "FARMER_RK_001"
    status: str
    verified_qty: int = 0
    verified_grade: str = "A"
    ipfs_cid: str = ""
    escrow_tx: str = ""

@app.post("/update_farmer_state")
async def update_state(update: StateUpdate):
    db = SessionLocal()
    farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == update.farmer_id).first()
    if farmer:
        farmer.status = update.status
        if update.verified_qty > 0:
            farmer.verified_qty = update.verified_qty
            farmer.verified_grade = update.verified_grade
            
        if hasattr(update, 'ipfs_cid') and update.ipfs_cid:
             farmer.ipfs_cid = update.ipfs_cid
             
        if hasattr(update, 'escrow_tx') and update.escrow_tx:
             farmer.escrow_tx = update.escrow_tx

        if update.status in ["RELEASED", "COMPLETED"]:
             farmer.delivery_ts = datetime.now().isoformat()
        
        db.commit()
        db.close()
        print(f"State Updated: {update.status} (Qty: {update.verified_qty})")
        return {"success": True}
    db.close()
    return {"success": False, "error": "Farmer not found in database"}

# --- AI VOICE COMMAND ENDPOINT (WEB -> AI) ---
class VoiceCommand(BaseModel):
    text: str
    language: str
    farmer_id: str

@app.post("/ai_voice_command")
async def ai_voice_command(cmd: VoiceCommand):
    print(f"🎙️ Received Voice Command [{cmd.language}]: {cmd.text}")
    db = SessionLocal()
    farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == cmd.farmer_id).first()
    
    if not farmer:
        # Auto-create for demo
        farmer = FarmerStateDB(farmer_id=cmd.farmer_id)
        farmer.set_name("Ramesh Kumar")
        db.add(farmer)
        db.commit()
    
    # NLP Parsing via Gemini
    try:
        prompt = f'''
        You are an agricultural parser.
        Extract the intent from the following text (it might be in {cmd.language}):
        Text: "{cmd.text}"
        
        Rules:
        1. Identify the crop name translated to English (e.g., Rice, Wheat, Cotton, Turmeric).
        2. Identify the quantity in kg as an integer.
        
        Return pure JSON like {{"crop": "Rice", "qty": 100}}. Do not return markdown blocks or anything else.
        '''
        response = model.generate_content(prompt)
        import json
        clean_text = response.text.strip().replace('```json', '').replace('```', '')
        data = json.loads(clean_text)
        
        crop = data.get('crop', '')
        qty = int(data.get('qty', 0))
        
        if crop and qty > 0:
            farmer.status = "PENDING_VERIFICATION"
            farmer.verified_qty = qty
            farmer.set_crop(crop)
            farmer.verified_grade = "Processing..."
            farmer.ussd_timestamp = datetime.now().isoformat()
            db.commit()
            print(f"✅ AI Parsed Successfully: {qty}kg of {crop}")
            
            # Generate personalized success messages based on language
            success_messages = {
                "en-IN": f"Deposit of {qty} kg of {crop} recorded successfully.",
                "ta-IN": f"{qty} kilo {crop} vaipu vetrigaramaga pathivu seiyapattathu.",
                "hi-IN": f"{qty} kilo {crop} jama safalta-purvak darj kiya gaya.",
                "te-IN": f"{qty} kilola {crop} deposit vijayavanthamga namodu cheyabadindi."
            }
            db.close()
            msg = success_messages.get(cmd.language, success_messages["en-IN"])
            return {"success": True, "message": msg, "data": data}
            
    except Exception as e:
        print(f"❌ Gemini Fallback Triggered: {e}")
        # Basic Regex Fallback in English if Gemini fails or quota exceeded
        import re
        crop_match = re.search(r'(rice|wheat|cotton|turmeric|mangoes)', cmd.text.lower())
        qty_match = re.search(r'(\d+)', cmd.text)
        
        if crop_match and qty_match:
            crop = crop_match.group(1).title()
            qty = int(qty_match.group(1))
            
            farmer.status = "PENDING_VERIFICATION"
            farmer.verified_qty = qty
            farmer.set_crop(crop)
            farmer.verified_grade = "Processing..."
            farmer.ussd_timestamp = datetime.now().isoformat()
            db.commit()
            db.close()
            return {"success": True, "message": f"Recorded {qty} kg {crop}.", "data": {"crop": crop, "qty": qty}}

    db.close()
    return {"success": False, "message": "I could not understand the crop or quantity. Please try again."}

# --- POLLING ENDPOINT (AI -> WEB) ---
@app.get("/farmer_state")
def get_state(farmer_id: str = "FARMER_RK_001"):
    db = SessionLocal()
    farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == farmer_id).first()
    if farmer:
        crop_name = farmer.get_crop()
        state = {
            "farmer_id": farmer.farmer_id,
            "name": farmer.get_name(),
            "crop": crop_name,
            "batch_id": "102",
            "status": farmer.status,
            "verified_qty": farmer.verified_qty,
            "verified_grade": farmer.verified_grade,
            "ussd_timestamp": farmer.ussd_timestamp,
            "ipfs_cid": farmer.ipfs_cid,
            "escrow_tx": farmer.escrow_tx,
            "delivery_ts": farmer.delivery_ts,
            "market_rate": get_latest_market_rate(crop_name)
        }
    else:
        state = {}
    db.close()
    return state

# --- ANTI-GRAVITY IPFS SIMULATOR ---
import hashlib
import json

IPFS_STORAGE_PATH = "./ipfs_storage/"
os.makedirs(IPFS_STORAGE_PATH, exist_ok=True)

@app.post("/accept_bid")
async def accept_bid(request: Request):
    db = SessionLocal()
    farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == "FARMER_RK_001").first()
    if farmer:
        farmer.status = "ACCEPTED"
        db.commit()
    db.close()
    return {"status": "ACCEPTED"}

@app.post("/upload_ipfs")
async def upload_ipfs(request: Request):
    try:
        data = await request.json()
        content_bytes = json.dumps(data, sort_keys=True).encode()
    except:
        content_bytes = await request.body()

    sha256 = hashlib.sha256()
    sha256.update(content_bytes)
    cid = sha256.hexdigest()

    try:
        with open(f"{IPFS_STORAGE_PATH}{cid}.json", "wb") as f:
            f.write(content_bytes)
    except: pass

    try:
        db = SessionLocal()
        existing = db.query(UploadDB).filter(UploadDB.cid == cid).first()
        if not existing:
            new_upload = UploadDB(cid=cid, data=content_bytes, timestamp=datetime.utcnow())
            db.add(new_upload)
            db.commit()
            print(f"✅ DB Persisted: {cid}")
        else:
            print(f"ℹ️ CID Verified in DB: {cid}")
        db.close()
    except Exception as e:
        print(f"❌ DB Error: {e}")

    print(f"IPFS UPLOAD SUCCESS: {cid}")
    return {"cid": cid, "uri": f"ipfs://{cid}"}


# --- USSD INTERFACE (AFRICA'S TALKING STANDARD) ---

@app.post("/ussd")
async def ussd_callback(
    sessionId: str = Form(...),
    serviceCode: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form("")
):
    print(f"USSD RECEIVED: sessionId={sessionId} text='{text}'")
    text = text.strip()
    response = ""

    # LANGUAGE DICTIONARY
    LANG = {
        "en": {
            "menu": "CON Welcome to ProcureChain\n1. Check Status\n2. New Deposit\n3. View Wallet",
            "status": "END Your Status: {status}\nListing: {qty}kg {crop}",
            "crop": "CON Select Crop:\n1. Wheat\n2. Rice\n3. Turmeric",
            "weight": "CON Enter Weight in KG for {crop}:",
            "success": "END Deposit of {qty}kg {crop} Recorded.\nWait for Officer Verification.",
            "error_crop": "END Invalid Crop Selection",
            "error_weight": "END Invalid Weight",
            "wallet": "END Wallet Balance: INR 0.00\nNo active escrows.",
            "invalid": "END Invalid Input"
        },
        "ta": { # Tamil
            "menu": "CON ProcureChain-kau Varavetkirom\n1. Nilai Saribarka (நிலை சரிபார்க்க)\n2. Puthiya Vaippu (புதிய வைப்பு)\n3. Panappai (பணப்பை)",
            "status": "END Ungal Nilai (உங்கள் நிலை): {status}\nListing: {qty}kg {crop}",
            "crop": "CON Payirai Thernthedukavum (பயிரை தேர்ந்தெடுக்கவும்):\n1. Wheat (கோதுமை)\n2. Rice (அரிசி)\n3. Turmeric (மஞ்சள்)",
            "weight": "CON {crop}-kau Edai (kg) Ullidavum (எடை யிடவும்):",
            "success": "END {qty}kg {crop} Pathivu Seyyapatathu (பதிவு செய்யப்பட்டது).\nOfficer Saribarippu Kathirukkavum.",
            "error_crop": "END Thavarana Payir (தவறான பயிர்)",
            "error_weight": "END Thavarana Edai (தவறான எடை)",
            "wallet": "END Balance: INR 0.00",
            "invalid": "END Thavarana Ullidu (தவறான உள்ளீடு)"
        },
        "hi": { # Hindi
            "menu": "CON ProcureChain me Swagat Hai\n1. Sthiti Janche (स्थिति जांचें)\n2. Nai Jama (नई जमा)\n3. Wallet Dekhe (वॉलेट देखें)",
            "status": "END Apki Sthiti: {status}\nListing: {qty}kg {crop}",
            "crop": "CON Fasal Chunay (फसल चुनें):\n1. Gehun (गेहूं)\n2. Chawal (चावल)\n3. Haldi (हल्दी)",
            "weight": "CON {crop} ke liye wazan (kg) dalein (वजन डालें):",
            "success": "END {qty}kg {crop} Darj kiya gaya (दर्ज किया गया)।\nOfficer Satyaoan ka intezar karein.",
            "error_crop": "END Galat Fasal (गलत फसल)",
            "error_weight": "END Galat Wazan (गलत वजन)",
            "wallet": "END Balance: INR 0.00",
            "invalid": "END Galat Input (गलत इनपुट)"
        }
    }

    if text == "":
        response = "CON Select Language / Bhasha:\n1. English\n2. Tamil\n3. Hindi"

    else:
        parts = text.split("*")
        lang_code = parts[0]
        
        selected_lang = "en"
        if lang_code == "2": selected_lang = "ta"
        elif lang_code == "3": selected_lang = "hi"
        
        L = LANG[selected_lang]
        
        if len(parts) == 1:
            response = L["menu"]
            
        else:
            action = parts[1]
            
            if action == "1":
                db = SessionLocal()
                farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == "FARMER_RK_001").first()
                if farmer:
                    status_display = farmer.status.replace("_", " ") if farmer.status else "Unknown"
                    response = L["status"].format(status=status_display, qty=farmer.verified_qty, crop=farmer.get_crop())
                else:
                    response = L["status"].format(status="Not Registered", qty=0, crop="None")
                db.close()

            elif action == "2" and len(parts) == 2:
                response = L["crop"]

            elif action.startswith("2") and len(parts) >= 3:
                if len(parts) == 3:
                    selection = parts[2]
                    crop_map = {"1": "Wheat", "2": "Rice", "3": "Turmeric"}
                    selected_crop = crop_map.get(selection, "Unknown")
                    
                    if selected_crop == "Unknown":
                        response = L["error_crop"]
                    else:
                        response = L["weight"].format(crop=selected_crop)
                        
                elif len(parts) == 4:
                    selection = parts[2]
                    crop_map = {"1": "Wheat", "2": "Rice", "3": "Turmeric"}
                    crop_name = crop_map.get(selection, "Unknown")
                    
                    try:
                        weight = int(parts[3])
                        
                        db = SessionLocal()
                        farmer = db.query(FarmerStateDB).filter(FarmerStateDB.farmer_id == "FARMER_RK_001").first()
                        if not farmer:
                            farmer = FarmerStateDB(farmer_id="FARMER_RK_001")
                            farmer.set_name("Ramesh Kumar")
                            db.add(farmer)
                        
                        farmer.status = "PENDING_VERIFICATION"
                        farmer.verified_qty = weight
                        farmer.set_crop(crop_name)
                        farmer.verified_grade = "Processing..."
                        farmer.ussd_timestamp = datetime.now().isoformat()
                        db.commit()
                        db.close()
                        
                        print(f"USSD DEPOSIT: {weight}kg {crop_name} -> Frontend Updated!")
                        response = L["success"].format(qty=weight, crop=crop_name)
                    except Exception as e:
                        print(e)
                        response = L["error_weight"]
            
            elif action == "3":
                response = L["wallet"]
                
            else:
                response = L["invalid"]

    try:
        print(f"RESPONDING: {response}")
    except:
        print("RESPONDING: [Unicode Text]")
        
    return Response(content=response, media_type="text/plain")
