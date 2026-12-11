import os
import sqlite3
import subprocess
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "velora-luxe-flagship-secret")
DB_PATH = os.environ.get("DB_PATH", "/app/data/velora.db")
APP_ENV = os.environ.get("APP_ENV", "PRODUCTION").upper()

WATCHES = [
    {
        "name": "Titanium Skeleton Tourbillon",
        "price": "$9,200",
        "caliber": "Cal. VL-01 • 72h Power Reserve",
        "desc": "Openworked grade-5 brushed titanium case revealing an 18k rose-gold balance wheel.",
        "img": "https://images.unsplash.com/photo-1614164185128-e4ec99c436d7?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Vanguard Rose Gold Chrono",
        "price": "$6,400",
        "caliber": "Cal. VL-88 • Column-Wheel",
        "desc": "Satin-finished 18k rose gold chronograph engineered for evening precision.",
        "img": "https://images.unsplash.com/photo-1587836374828-4dbafa94cf0e?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Chrono Slate Carbon",
        "price": "$5,800",
        "caliber": "Cal. VL-42 • Forged Carbon",
        "desc": "Matte slate dial paired with anti-reflective sapphire crystal and steel bracelet.",
        "img": "https://images.unsplash.com/photo-1547996160-81dfa63595aa?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Celestial Moonphase Rose",
        "price": "$7,900",
        "caliber": "Cal. VL-19 • Astronomical",
        "desc": "Aventurine midnight dial with precision lunar disc and hand-stitched alligator strap.",
        "img": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Apex Diver 300M Titanium",
        "price": "$4,950",
        "caliber": "Cal. VL-30 • Ceramic Bezel",
        "desc": "Unidirectional slate ceramic bezel with Super-LumiNova indices and helium valve.",
        "img": "https://images.unsplash.com/photo-1539874754764-5a96559165b0?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Sovereign Perpetual Calendar",
        "price": "$11,500",
        "caliber": "Cal. VL-99 • Grand Complication",
        "desc": "Displays day, date, month, and leap year automatically inside a slim rose-gold case.",
        "img": "https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Nocturne GMT Worldtimer",
        "price": "$6,850",
        "caliber": "Cal. VL-24 • Dual Timezone",
        "desc": "24-city slate ring with independent rose-gold GMT hand for global collectors.",
        "img": "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?auto=format&fit=crop&w=700&q=80"
    },
    {
        "name": "Atelier Heritage Dress 38",
        "price": "$4,400",
        "caliber": "Cal. VL-12 • Ultra-Thin",
        "desc": "Minimalist guilloche slate dial framed in polished rose gold at 6.8mm thickness.",
        "img": "https://images.unsplash.com/photo-1542496658-e33a6d0d50f6?auto=format&fit=crop&w=700&q=80"
    }
]

def init_db():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            watch_model TEXT NOT NULL,
            price TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            environment TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS vip_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VELORA LUXE | Haute Horology & Swiss Timepieces</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-slate: #0b0d12;
            --surface: #121620;
            --card-bg: rgba(20, 24, 34, 0.94);
            --rose-gold: #d99b78;
            --rose-light: #f4d7c6;
            --steel-text: #9aa5b8;
            --border-subtle: rgba(217, 155, 120, 0.24);
        }
        * { box-sizing: border-box; scroll-behavior: smooth; }
        body {
            margin: 0;
            font-family: 'Poppins', sans-serif;
            background-color: var(--bg-slate);
            color: #eef2f7;
            overflow-x: hidden;
        }
        nav {
            position: sticky;
            top: 0;
            z-index: 100;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 6%;
            background: rgba(11, 13, 18, 0.95);
            backdrop-filter: blur(12px);
            border-bottom: 1px solid var(--border-subtle);
        }
        .brand {
            font-family: 'Playfair Display', serif;
            font-size: 1.6rem;
            font-weight: 700;
            color: var(--rose-light);
            letter-spacing: 1px;
        }
        .brand span {
            color: var(--rose-gold);
            font-size: 0.8rem;
            font-family: 'Poppins', sans-serif;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-left: 8px;
        }
        .nav-links {
            display: flex;
            align-items: center;
            gap: 24px;
        }
        .nav-links a {
            color: #cbd5e1;
            text-decoration: none;
            font-size: 0.88rem;
            transition: color 0.2s;
        }
        .nav-links a:hover { color: var(--rose-gold); }
        .env-badge {
            padding: 6px 13px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.8px;
            {% if app_env == 'STAGING' %}
            background: rgba(245, 158, 11, 0.16);
            color: #fbbf24;
            border: 1px solid rgba(245, 158, 11, 0.5);
            {% else %}
            background: rgba(16, 185, 129, 0.16);
            color: #34d399;
            border: 1px solid rgba(16, 185, 129, 0.5);
            {% endif %}
        }
        .btn-rose {
            background: linear-gradient(135deg, #e2aa88, #c4835e);
            color: #0b0d12 !important;
            font-weight: 600;
            padding: 9px 20px;
            border: none;
            border-radius: 7px;
            cursor: pointer;
            text-decoration: none;
            font-size: 0.88rem;
            display: inline-block;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .btn-rose:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(217, 155, 120, 0.32);
        }
        .btn-ghost {
            border: 1px solid var(--border-subtle);
            color: var(--rose-light);
            padding: 11px 22px;
            border-radius: 7px;
            text-decoration: none;
            font-size: 0.9rem;
            display: inline-block;
        }
        .btn-ghost:hover { background: rgba(217, 155, 120, 0.1); }
        .btn-danger {
            background: linear-gradient(135deg, #c0392b, #96281b);
            color: #fff;
            padding: 8px 16px;
            border-radius: 6px;
            font-weight: 600;
            border: none;
            cursor: pointer;
            font-size: 0.8rem;
        }
        .hero {
            min-height: 84vh;
            display: flex;
            align-items: center;
            padding: 65px 6%;
            background:
                linear-gradient(90deg, rgba(11, 13, 18, 0.96) 38%, rgba(11, 13, 18, 0.65) 72%, rgba(11, 13, 18, 0.88) 100%),
                url('https://images.unsplash.com/photo-1523170335258-f5ed11844a49?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
            border-bottom: 1px solid var(--border-subtle);
        }
        .hero-box { max-width: 670px; }
        .kicker {
            display: inline-block;
            padding: 5px 14px;
            border: 1px solid var(--rose-gold);
            border-radius: 20px;
            color: var(--rose-gold);
            font-size: 0.78rem;
            letter-spacing: 1.8px;
            text-transform: uppercase;
            margin-bottom: 16px;
        }
        .hero h1 {
            font-family: 'Playfair Display', serif;
            font-size: 3.35rem;
            line-height: 1.14;
            margin: 0 0 16px;
            color: #ffffff;
        }
        .hero p {
            color: var(--steel-text);
            font-size: 1rem;
            line-height: 1.7;
            margin-bottom: 24px;
        }
        .telemetry-box {
            background: rgba(22, 18, 24, 0.9);
            border: 1px solid rgba(217, 155, 120, 0.4);
            border-radius: 10px;
            padding: 15px 18px;
            margin: 22px 0;
        }
        .telemetry-box h4 {
            margin: 0 0 5px;
            color: var(--rose-light);
            font-size: 0.9rem;
        }
        .telemetry-box p {
            margin: 0 0 11px;
            font-size: 0.81rem;
            color: var(--steel-text);
        }
        .metrics {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            padding: 36px 6%;
            background: #0f1219;
            border-bottom: 1px solid var(--border-subtle);
            text-align: center;
        }
        .metric-box h3 {
            font-family: 'Playfair Display', serif;
            font-size: 2.05rem;
            color: var(--rose-gold);
            margin: 0;
        }
        .metric-box p {
            margin: 6px 0 0;
            color: var(--steel-text);
            font-size: 0.84rem;
        }
        .section { padding: 70px 6%; }
        .section-head { text-align: center; margin-bottom: 44px; }
        .section-head h2 {
            font-family: 'Playfair Display', serif;
            font-size: 2.25rem;
            color: var(--rose-light);
            margin: 0 0 8px;
        }
        .section-head p { color: var(--steel-text); margin: 0; }
        .atelier-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 24px;
        }
        .atelier-card {
            background: var(--card-bg);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 26px;
            text-align: center;
        }
        .atelier-card h4 { color: var(--rose-gold); margin: 0 0 10px; font-size: 1.08rem; }
        .atelier-card p { color: var(--steel-text); font-size: 0.85rem; margin: 0; line-height: 1.65; }
        .watch-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 24px;
        }
        .watch-card {
            background: var(--card-bg);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.25s, border-color 0.25s;
        }
        .watch-card:hover {
            transform: translateY(-5px);
            border-color: var(--rose-gold);
        }
        .watch-card img {
            width: 100%;
            height: 205px;
            object-fit: cover;
        }
        .watch-body {
            padding: 18px;
            display: flex;
            flex-direction: column;
            flex-grow: 1;
        }
        .watch-top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 10px;
            margin-bottom: 6px;
        }
        .watch-top h4 { margin: 0; color: #fff; font-size: 1.02rem; }
        .watch-price { color: var(--rose-gold); font-weight: 600; white-space: nowrap; }
        .caliber-tag {
            font-size: 0.74rem;
            color: var(--rose-light);
            opacity: 0.85;
            margin-bottom: 8px;
        }
        .watch-body p {
            color: var(--steel-text);
            font-size: 0.82rem;
            margin: 0 0 16px;
            line-height: 1.55;
            flex-grow: 1;
        }
        .ledger-section {
            background:
                linear-gradient(rgba(11, 13, 18, 0.93), rgba(11, 13, 18, 0.96)),
                url('https://images.unsplash.com/photo-1509048191080-d2984bad6ae5?auto=format&fit=crop&w=1600&q=80') center/cover fixed;
            border-top: 1px solid var(--border-subtle);
        }
        .ledger-grid {
            display: grid;
            grid-template-columns: 1fr 1.45fr;
            gap: 28px;
            max-width: 1140px;
            margin: 0 auto;
        }
        .panel {
            background: var(--card-bg);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 26px;
        }
        .panel h3 {
            font-family: 'Playfair Display', serif;
            color: var(--rose-light);
            margin-top: 0;
        }
        label { display: block; font-size: 0.84rem; color: #cbd5e1; margin-top: 10px; }
        input, select {
            width: 100%;
            padding: 11px 14px;
            margin-top: 6px;
            border-radius: 8px;
            border: 1px solid #283042;
            background: #0a0c10;
            color: #fff;
            font-family: inherit;
        }
        table { width: 100%; border-collapse: collapse; margin-top: 8px; }
        th, td {
            text-align: left;
            padding: 10px 8px;
            border-bottom: 1px solid #222938;
            font-size: 0.85rem;
        }
        th { color: var(--rose-gold); }
        .toast {
            max-width: 1140px;
            margin: 0 auto 24px;
            padding: 13px 18px;
            border-radius: 8px;
            background: rgba(217, 155, 120, 0.16);
            border: 1px solid var(--rose-gold);
            color: var(--rose-light);
            text-align: center;
        }
        .modal {
            display: none;
            position: fixed;
            z-index: 200;
            left: 0; top: 0;
            width: 100%; height: 100%;
            background: rgba(0,0,0,0.8);
            align-items: center;
            justify-content: center;
        }
        .modal-content {
            background: #141822;
            border: 1px solid var(--rose-gold);
            border-radius: 14px;
            padding: 28px;
            width: 90%;
            max-width: 430px;
        }
        .modal-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }
        .modal-head h3 { margin: 0; color: var(--rose-light); font-family: 'Playfair Display', serif; }
        .close-btn { color: #aaa; font-size: 24px; cursor: pointer; }
        footer {
            text-align: center;
            padding: 26px;
            background: #080a0e;
            border-top: 1px solid var(--border-subtle);
            color: var(--steel-text);
            font-size: 0.84rem;
        }
        @media (max-width: 820px) {
            .metrics { grid-template-columns: repeat(2, 1fr); }
            .ledger-grid { grid-template-columns: 1fr; }
            .hero h1 { font-size: 2.35rem; }
            .nav-links a { display: none; }
        }
    </style>
</head>
<body>
    <nav>
        <div class="brand">VELORA LUXE <span>Haute Horology</span></div>
        <div class="nav-links">
            <a href="#home">Home</a>
            <a href="#atelier">Atelier & Craft</a>
            <a href="#collection">Timepieces (8)</a>
            <a href="#ledger">Order Ledger</a>
            <div class="env-badge">
                {% if app_env == 'STAGING' %}
                    STAGING • PORT 8081
                {% else %}
                    PRODUCTION • PORT 80
                {% endif %}
            </div>
            <button class="btn-rose" onclick="openModal('vipModal')">VIP Concierge</button>
        </div>
    </nav>

    <section class="hero" id="home">
        <div class="hero-box">
            <div class="kicker">Slate Titanium & Rose Gold • Geneva Atelier</div>
            <h1>VELORA LUXE — HAUTE HOROLOGY & INNOVATION.</h1>
            <p>Architectural Swiss mechanics delivered via a 9-stage DevSecOps Jenkins pipeline: Gitleaks secret check, Bandit code audit, Trivy image scan, Staging preview (8081), manual approval gate, and Production release (80).</p>

            <div class="telemetry-box">
                <h4>Container Health & CloudWatch CPU Stress Telemetry</h4>
                <p>Simulate sustained CPU load inside the active container to test monitoring and observability alerts.</p>
                <form method="POST" action="/stress" style="margin:0;">
                    <button type="submit" class="btn-danger">Trigger CPU Telemetry Spike</button>
                </form>
            </div>

            <div style="display:flex; gap:14px; flex-wrap:wrap;">
                <a href="#collection" class="btn-rose" style="padding:12px 26px;">Explore 8 Masterpieces</a>
                <a href="#ledger" class="btn-ghost">Live SQLite Registry</a>
            </div>
        </div>
    </section>

    <section class="metrics">
        <div class="metric-box">
            <h3>15,000+</h3>
            <p>Collector Timepieces</p>
        </div>
        <div class="metric-box">
            <h3>48</h3>
            <p>In-House Calibers</p>
        </div>
        <div class="metric-box">
            <h3>99.98%</h3>
            <p>Chronometer Precision</p>
        </div>
        <div class="metric-box">
            <h3>9-Stage</h3>
            <p>DevSecOps Automation</p>
        </div>
    </section>

    <section class="section" id="atelier">
        <div class="section-head">
            <h2>Atelier Craftsmanship & Cloud Engineering</h2>
            <p>Swiss watchmaking precision paired with zero-downtime release engineering</p>
        </div>
        <div class="atelier-grid">
            <div class="atelier-card">
                <h4>Grade-5 Titanium & 18k Rose Gold</h4>
                <p>Micro-blasted titanium cases hand-chamfered with warm 18-karat rose gold bridges and sapphire exhibition casebacks.</p>
            </div>
            <div class="atelier-card">
                <h4>Private Collector Concierge</h4>
                <p>Bespoke engraving, certified COSC chronometer documentation, and insured global vault delivery for VIP members.</p>
            </div>
            <div class="atelier-card">
                <h4>Multi-Environment Release Gate</h4>
                <p>Every catalog update is security-scanned with Bandit & Trivy, verified on Staging (8081), and approved before Production (80).</p>
            </div>
        </div>
    </section>

    <section class="section" id="collection" style="padding-top:10px;">
        <div class="section-head">
            <h2>Curated Haute Horology Collection</h2>
            <p>Select any timepiece below for instant modal reservation or checkout</p>
        </div>
        <div class="watch-grid">
            {% for w in watches %}
            <div class="watch-card">
                <img src="{{ w.img }}" alt="{{ w.name }}">
                <div class="watch-body">
                    <div class="watch-top">
                        <h4>{{ w.name }}</h4>
                        <span class="watch-price">{{ w.price }}</span>
                    </div>
                    <div class="caliber-tag">{{ w.caliber }}</div>
                    <p>{{ w.desc }}</p>
                    <button class="btn-rose" style="width:100%;" onclick="openOrderModal('{{ w.name }}', '{{ w.price }}')">Reserve Timepiece</button>
                </div>
            </div>
            {% endfor %}
        </div>
    </section>

    <section class="section ledger-section" id="ledger">
        <div class="section-head">
            <h2>Persistent Order Registry (SQLite)</h2>
            <p>Orders persist on EC2 host volumes across every container build and Jenkins deployment</p>
        </div>

        {% with messages = get_flashed_messages() %}
          {% if messages %}
            <div class="toast">{{ messages[0] }}</div>
          {% endif %}
        {% endwith %}

        <div class="ledger-grid">
            <div class="panel">
                <h3>Direct Boutique Checkout</h3>
                <form method="POST" action="/order">
                    <label>Client Name</label>
                    <input type="text" name="customer_name" placeholder="e.g. Bushra" required>

                    <label>Select Timepiece</label>
                    <select name="watch_model" id="watchModel" onchange="syncPrice()">
                        {% for w in watches %}
                        <option value="{{ w.name }}" data-price="{{ w.price }}">{{ w.name }} ({{ w.price }})</option>
                        {% endfor %}
                    </select>
                    <input type="hidden" name="price" id="watchPrice" value="{{ watches[0].price }}">

                    <label>Quantity</label>
                    <input type="number" name="quantity" value="1" min="1" max="10" required>

                    <button type="submit" class="btn-rose" style="width:100%; margin-top:16px; padding:12px;">Confirm Reservation</button>
                </form>
            </div>

            <div class="panel">
                <h3>Recorded Collector Orders ({{ orders|length }})</h3>
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Client</th>
                            <th>Timepiece</th>
                            <th>Price</th>
                            <th>Qty</th>
                            <th>Env</th>
                            <th>Timestamp</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for o in orders %}
                        <tr>
                            <td>{{ o[0] }}</td>
                            <td>{{ o[1] }}</td>
                            <td>{{ o[2] }}</td>
                            <td>{{ o[3] }}</td>
                            <td>{{ o[4] }}</td>
                            <td>{{ o[5] }}</td>
                            <td>{{ o[6] }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="7" style="color: var(--steel-text);">No orders recorded yet. Reserve the first timepiece!</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <footer>
        © 2026 VELORA LUXE Geneva • 9-Stage DevSecOps Pipeline on AWS EC2
    </footer>

    <div id="orderModal" class="modal">
        <div class="modal-content">
            <div class="modal-head">
                <h3 id="modalTitle">Reserve Timepiece</h3>
                <span class="close-btn" onclick="closeModal('orderModal')">&times;</span>
            </div>
            <form method="POST" action="/order">
                <input type="hidden" name="watch_model" id="modalModelInput">
                <input type="hidden" name="price" id="modalPriceInput">
                <label>Client Full Name</label>
                <input type="text" name="customer_name" placeholder="Enter your name" required>
                <label>Quantity</label>
                <input type="number" name="quantity" value="1" min="1" max="10" required>
                <button type="submit" class="btn-rose" style="width:100%; margin-top:16px; padding:12px;">Confirm Instant Order</button>
            </form>
        </div>
    </div>

    <div id="vipModal" class="modal">
        <div class="modal-content">
            <div class="modal-head">
                <h3>Join VIP Collector Club</h3>
                <span class="close-btn" onclick="closeModal('vipModal')">&times;</span>
            </div>
            <form method="POST" action="/vip">
                <label>Collector Name</label>
                <input type="text" name="full_name" placeholder="e.g. Bushra" required>
                <label>Email Address</label>
                <input type="email" name="email" placeholder="collector@veloraluxe.com" required>
                <button type="submit" class="btn-rose" style="width:100%; margin-top:16px; padding:12px;">Request Private Access</button>
            </form>
        </div>
    </div>

    <script>
        function syncPrice() {
            const sel = document.getElementById('watchModel');
            const opt = sel.options[sel.selectedIndex];
            document.getElementById('watchPrice').value = opt.getAttribute('data-price');
        }
        function openOrderModal(model, price) {
            document.getElementById('modalTitle').innerText = model + ' (' + price + ')';
            document.getElementById('modalModelInput').value = model;
            document.getElementById('modalPriceInput').value = price;
            document.getElementById('orderModal').style.display = 'flex';
        }
        function openModal(id) {
            document.getElementById(id).style.display = 'flex';
        }
        function closeModal(id) {
            document.getElementById(id).style.display = 'none';
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, customer_name, watch_model, price, quantity, environment, created_at FROM orders ORDER BY id DESC")
    orders = c.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, orders=orders, app_env=APP_ENV, watches=WATCHES)

@app.route("/order", methods=["POST"])
def create_order():
    customer_name = request.form.get("customer_name", "").strip()
    watch_model = request.form.get("watch_model", "Titanium Skeleton Tourbillon")
    price = request.form.get("price", "$9,200")
    quantity = int(request.form.get("quantity", 1))
    if customer_name:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO orders (customer_name, watch_model, price, quantity, environment, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (customer_name, watch_model, price, quantity, APP_ENV, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
        flash(f"Reservation for {watch_model} ({APP_ENV}) persisted in SQLite database.")
    return redirect(url_for("index") + "#ledger")

@app.route("/vip", methods=["POST"])
def register_vip():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    if full_name and email:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT OR IGNORE INTO vip_members (full_name, email, created_at) VALUES (?, ?, ?)",
            (full_name, email, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
        flash(f"Welcome {full_name}! VIP Concierge membership registered ({APP_ENV}).")
    return redirect(url_for("index"))

@app.route("/stress", methods=["POST"])
def stress():
    subprocess.Popen(["python3", "-c", "import time; end=time.time()+30; [x*x for x in range(10**7) while time.time()<end]"])
    flash(f"CPU telemetry spike initiated for 30 seconds on {APP_ENV} container!")
    return redirect(url_for("index"))

@app.route("/health")
def health():
    return {"status": "ok", "brand": "VELORA LUXE", "env": APP_ENV}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
