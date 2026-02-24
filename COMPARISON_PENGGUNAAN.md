# 📖 Cara Pakai - Original multi.py vs Refactored

## 🔵 ORIGINAL: Cara Pakai multi.py

### Lokasi
```bash
/home/sysop/.openclaw/workspace/streamhub/factory/multi.py
```

### Struktur Kode (145 lines, 1 file)

```python
import json, subprocess, urllib.request, ffmpeg, threading, time
from subprocess import TimeoutExpired

def process():
    # 1. Hardcoded configuration
    destination = 'udp://192.168.200.5:9991'
    keyint = 'keyint=24:min-keyint=24:no-scenecut'
    vfilter = "scale=1280:-1,format=yuv420p"
    video_output = 'mpegts'
    video_format = "22"
    
    # 2. Logo paths (hardcoded)
    broadcast_logo = "/home/velolab/defa/defa.png"
    add_logo = "/home/velolab/defa/add_logotv2.png"
    
    # 3. Complex filter string (hardcoded)
    broadcast_logo_set = "[1:v]setpts=PTS-STARTPTS[bg]; ..."
    
    # 4. Load URLs
    json_data = get_json(file_json)
    
    # 5. Manual loop untuk processing
    for i in range(len(json_data)):
        _youtube_process = subprocess.Popen((...))
        _ffmpeg_process = subprocess.Popen((...))

def main():
    thread = threading.Thread(target=process)
    thread.start()
```

### Cara Pakai Original

#### 1. Edit Kode Langsung

```bash
cd /home/sysop/.openclaw/workspace/streamhub/factory

# Edit multi.py
nano multi.py

# Ubah hardcoded values:
# - destination = 'udp://IP_TUJUAN:PORT'
# - broadcast_logo = '/path/ke/logo.png'
# - video_format = '22' atau format lain
```

#### 2. Buat File JSON

```bash
cd /home/sysop/.openclaw/workspace/streamhub/factory

cat > youtube-uhd.json << EOF
[
  "https://www.youtube.com/watch?v=6BWFR_Xg7_c"
]
EOF
```

#### 3. Jalankan

```bash
# Cara 1: Direct run
cd /home/sysop/.openclaw/workspace/streamhub/factory
python3 multi.py

# Cara 2: Sebagai module
python3 -c "from multi import main; main()"
```

---

## 🟢 REFACTORED: Cara Pakai Baru

### Lokasi
```bash
/home/sysop/.openclaw/workspace/streamhub-refactor/
```

### Struktur (16 modules, 1,275 lines)

```
streamhub-refactor/
├── config/settings.py       ← Configuration
├── core/downloader.py        ← YtDlp wrapper
├── core/streamer.py          ← FFmpeg wrapper
├── core/processor.py         ← Orchestration
├── filters/video_filters.py  ← Filters
├── utils/logger.py           ← Logging
├── utils/validators.py       ← Validation
├── legacy_migrator.py        ← Drop-in replacement
└── main.py                   ← New entry point
```

### Cara Pakai Baru

#### 1. Setup Environment

```bash
cd /home/sysop/.openclaw/workspace/streamhub-refactor

# Create .env dari template
cp .env.example .env

# Edit .env (tidak perlu edit kode!)
nano .env
```

#### 2. Setup Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### 3. Buat File JSON

```bash
cat > youtube-uhd.json << EOF
[
  "https://www.youtube.com/watch?v=6BWFR_Xg7_c"
]
EOF
```

#### 4. Jalankan (3 Mode)

**Mode A: Legacy (sama persis dengan original)**
```bash
python legacy_migrator.py
```

**Mode B: New Architecture**
```bash
python main.py --config youtube-uhd.json
```

**Mode C: Quick Start**
```bash
./quickstart.sh
```

---

## 📊 Perbandingan: Original vs Refactored

| Aspect | Original (multi.py) | Refactored |
|--------|---------------------|------------|
| **Konfigurasi** | Edit kode langsung | Environment variables |
| **Setup** | Python saja | Python + virtual env |
| **Dependency** | System-wide | Isolated (venv) |
| **Testing** | Tidak bisa | 85 tests |
| **Error handling** | Minimal | Comprehensive |
| **Logging** | print() | Structured logger |
| **Validasi** | Manual | Built-in validators |

---

## 🔧 Contoh Praktis: Sama Sama Streaming YouTube

### ORIGINAL: multi.py

```bash
# 1. Edit kode
cd /home/sysop/.openclaw/workspace/streamhub/factory
nano multi.py
# Ubah: destination = 'udp://192.168.200.5:9991'
# Ubah: file_json = "youtube-uhd.json"

# 2. Buat file JSON
echo '["https://www.youtube.com/watch?v=6BWFR_Xg7_c"]' > youtube-uhd.json

# 3. Jalankan
python3 multi.py
```

**Problems:**
- ❌ Harus edit kode untuk ganti destination
- ❌ Tidak ada error handling
- ❌ Tidak bisa test
- ❌ Susah debug

---

### REFACTORED: Cara Baru

```bash
# 1. Setup environment
cd /home/sysop/.openclaw/workspace/streamhub-refactor
cp .env.example .env

# 2. Edit .env (bukan kode!)
nano .env
# Ubah: STREAM_DESTINATION=udp://192.168.200.5:9991

# 3. Install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. Buat file JSON
echo '["https://www.youtube.com/watch?v=6BWFR_Xg7_c"]' > youtube-uhd.json

# 5. Validate dulu
python main.py --validate-only

# 6. Jalankan
python legacy_migrator.py
```

**Benefits:**
- ✅ Tidak perlu edit kode
- ✅ Error handling otomatis
- ✅ Bisa test (85 tests)
- ✅ Mudah debug
- ✅ Configuration via .env

---

## 🎯 Mana Yang Harus Dipakai?

### Pakai Original (multi.py) kalau:

- ✅ Sudah terlanjur digunakan di production
- ✅ Tidak mau ribet setup
- ✅ Butuh simple solution cepat
- ✅ Tidak butuh testing/debugging

### Pakai Refactored kalau:

- ✅ Project baru atau mau upgrade
- ✅ Butuh testing (85 tests)
- ✅ Butuh error handling
- ✅ Butuh flexibility (ganti config tanpa edit kode)
- ✅ Butuh documentation lengkap
- ✅ Mau maintainable long-term

---

## 🔄 Migration Path: Original → Refactored

### Step 1: Install Refactored

```bash
cd /home/sysop/.openclaw/workspace/streamhub-refactor
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Copy Konfigurasi

```bash
# Dari original multi.py, ambil values:
# destination = 'udp://192.168.200.5:9991'
# broadcast_logo = '/path/to/logo.png'
# video_format = '22'

# Paste ke .env
nano .env
STREAM_DESTINATION=udp://192.168.200.5:9991
BROADCAST_LOGO=/path/to/logo.png
VIDEO_FORMAT=22
```

### Step 3: Copy File JSON

```bash
# Copy dari original
cp /home/sysop/.openclaw/workspace/streamhub/factory/youtube-uhd.json .
```

### Step 4: Test Run

```bash
# Validate
python main.py --validate-only

# Run legacy mode (sama persis)
python legacy_migrator.py
```

### Step 5: Kalau OK, Replace

```bash
# Di production/systemd script:
# OLD: python3 /path/to/multi.py
# NEW: source /path/to/venv/bin/activate && python /path/to/legacy_migrator.py
```

---

## 📝 Contoh: Systemd Service

### Original (multi.py)

```ini
[Unit]
Description=StreamHub Original
After=network.target

[Service]
Type=simple
WorkingDirectory=/home/sysop/.openclaw/workspace/streamhub/factory
ExecStart=/usr/bin/python3 multi.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### Refactored

```ini
[Unit]
Description=StreamHub Refactored
After=network.target

[Service]
Type=simple
WorkingDirectory=/home/sysop/.openclaw/workspace/streamhub-refactor
Environment="PATH=/home/sysop/.openclaw/workspace/streamhub-refactor/.venv/bin"
ExecStart=/home/sysop/.openclaw/workspace/streamhub-refactor/.venv/bin/python legacy_migrator.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

---

## 🎓 Summary

| Pertanyaan | Jawaban |
|------------|----------|
| **Cara pakai original?** | Edit `multi.py`, langsung jalankan |
| **Cara pakai refactor?** | Setup venv, edit `.env`, jalankan `legacy_migrator.py` |
| **Bedanya apa?** | Refactor punya testing, error handling, config via env |
| **Mana yang mudah?** | Original (lebih simple) |
| **Mana yang better?** | Refactored (lebih maintainable) |
| **Bisa pakai bareng?** | Ya! Original dan refactor bisa coexist |

---

## 🚀 Rekomendasi

**Untuk sekarang:** Pakai **original** di production, **refactor** untuk development

**Untuk ke depan:** Migrate pelan-pelan ke **refactor** setelah testing thorough

**Pertama kali:** Test **refactor** di development environment dulu!

---

Punya pertanyaan lebih spesifik? Tanya aja! 🤔
