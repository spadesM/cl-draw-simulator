# 🏆 UEFA Champions League 36-Team League Phase Simulator & Live Draw Studio

A modern, high-performance web application that executes mass parallel Monte Carlo simulations for the **official 36-team UEFA Champions League League Phase (Swiss System)**, calculates exact 36×36 matchup odds across Pots and Countries, and features a real-time **UEFA Live Draw Studio** powered by FastAPI, WebSockets, and Next.js 15.

---

## 📌 Official UEFA League Phase Rules Implemented

1. **Single 36-Team League Table (No Groups):** All 36 clubs compete in a single league phase ranking.
2. **4 Seeding Pots (9 teams each):** Seeded by UEFA club coefficient.
3. **8 Matches per Team:** Every club plays against **2 opponents from each of the 4 pots** (2 from Pot 1, 2 from Pot 2, 2 from Pot 3, 2 from Pot 4).
4. **4 Home / 4 Away Balance:** Exactly **1 match at Home and 1 match Away** per pot (Total: 144 matches in the tournament).
5. **Country Protection:** No matches between clubs from the same national association (e.g. Galatasaray vs Fenerbahçe = 0%).
6. **Max 2 Opponents per Association:** A club can face at most **2 opponents from any single other country** (e.g. Bayern can play at most 2 English clubs).
7. **No Rematches:** A team plays each opponent only once in the league phase.
8. **Incompatible Countries:** Geopolitical exclusions (e.g. Ukraine ↔ Russia).

---

## 🚀 Quick Start / Nasıl Çalıştırılır?

### 1. Backend Kurulumu ve Başlatma (FastAPI)

Terminal 1:

```powershell
# 1. Backend klasörüne gidin
cd c:\Repos\ucl-draw\backend

# 2. Gerekli Python kütüphanelerini yükleyin
pip install -r requirements.txt

# 3. FastAPI sunucusunu başlatın
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

* 🌐 **Swagger API Dokümantasyonu:** [http://localhost:8000/docs](http://localhost:8000/docs)
* 🩺 **Sağlık Kontrolü:** [http://localhost:8000/health](http://localhost:8000/health)
* ⚡ **WebSocket Akışı:** `ws://localhost:8000/ws/live-draw`

---

### 2. Frontend Kurulumu ve Başlatma (Next.js)

Terminal 2:

```powershell
# 1. Frontend klasörüne gidin
cd c:\Repos\ucl-draw\frontend

# 2. Node 20 ortamını PATH'e ekleyin (gerekirse)
$env:Path = "$env:LOCALAPPDATA\Programs\node20\node-v20.18.0-win-x64;" + $env:Path

# 3. Geliştirme sunucusunu başlatın
npm run dev
```

* 🖥️ **Web Uygulaması Dashboard:** [http://localhost:3000](http://localhost:3000)

---

## 🧪 Testleri Çalıştırma (Automated Test Suites)

```powershell
cd c:\Repos\ucl-draw\backend

# 36-Takım Lig Aşaması Kural, REST API ve WebSocket Testi:
python tests/test_league_format.py
```

Frontend production derleme testi:

```powershell
cd c:\Repos\ucl-draw\frontend
$env:Path = "$env:LOCALAPPDATA\Programs\node20\node-v20.18.0-win-x64;" + $env:Path
npm run build
```

---

## 📊 Ekranlar ve Özellikler

1. **36 × 36 Olasılık Matrisi (Global Overview):**
   - 36 takımın birbirleriyle eşleşme olasılıkları, Torba bazlı filtreleme, Ev/Deplasman oranları.
   - 4 Torba özet kartları ve simülasyon çalıştırıcı (1K, 5K, 10K).

2. **Takım Analizi & 8 Rakip Dağılımı (Team Insights):**
   - Herhangi bir takım seçildiğinde (örn. **Galatasaray**):
     - Torba 1'den en olası rakipler (1 Ev, 1 Deplasman)
     - Torba 2'den en olası rakipler (1 Ev, 1 Deplasman)
     - Torba 3'ten en olası rakipler (1 Ev, 1 Deplasman)
     - Torba 4'ten en olası rakipler (1 Ev, 1 Deplasman)
     - Toplam katsayı zorluk puanı (Beklenen, En kolay kura, En zor kura).

3. **UEFA Canlı Kura Stüdyosu (Live Draw Studio):**
   - Sol tarafta fiziki kura topu seçimi (kulüp seçilir).
   - "Draw 8 Opponents" butonuna basıldığında UEFA süper bilgisayar algoritması o takımın 8 rakibini ve ev/deplasman durumunu anında belirler.
   - Sağ tarafta 36 takımlı canlı lig fikstür tablosu güncellenir.
   - Kalan takımların olasılıkları alt-saniyede yeniden hesaplanıp ekrana yansıtılır.
