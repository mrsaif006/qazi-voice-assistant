# 🎤 QAZI — Roman Urdu Voice Assistant (Full Access)

Seedha bolo, seedha karega. DeepSeek AI + AppleScript/shell full access — naye kaam ke liye code add nahi karna parta, khud script likh leta hai.

## Run
```bash
cd /Users/dev/voice-assistant
source .venv/bin/activate
python3 qazi.py
```

## Kya kya bol sakte ho

| Tum bolo | Qazi kare |
|---|---|
| "pehla pehla pyar laga do" | Pehla video seedha play (usi YouTube tab mein) |
| "gana roko" / "agla gana" | Pause / next |
| "ali ko whatsapp karo ke der ho jayegi" | Contacts se number le kar message bhejega |
| "screenshot le lo" | Desktop pe save |
| "battery kitni hai" | Bol kar bataega |
| "dark mode laga do" | On/off |
| "chrome kholo" / "preview kholo" | Koi bhi app |
| "youtube kholo" / "gmail kholo" | Koi bhi website |
| "probe v2 kholo" | Project folder |
| "wifi band karo" / "awaz barhao" | System control |
| "kya haal hai" | Roman Urdu gup-shup (context yaad rakhta hai) |
| **"bye" / "qazi band ho jao"** | Band |

Khatarnak kaam (files delete, shutdown...) se pehle **"pakka karna hai?"** pooche ga — "haan" bolo to karega.

## One-time setup (behtar music control ke liye)
Chrome menu: **View → Developer → Allow JavaScript from Apple Events** on kar do.
Pehli dafa WhatsApp auto-send pe macOS **Accessibility permission** mange ga — Allow kar dena.

## Test
```bash
python3 qazi.py --check
```

## Naya project add karna
`qazi.py` mein `PROJECTS` dict mein ek line dalo — bas.
