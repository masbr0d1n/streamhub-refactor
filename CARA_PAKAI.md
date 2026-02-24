# 🚀 StreamHub - Cara Pakai

## 📋 Daftar Isi

1. [Instalasi](#instalasi)
2. [Konfigurasi](#konfigurasi)
3. [Cara Pakai](#cara-pakai)
4. [Contoh Penggunaan](#contoh-penggunaan)
5. [Troubleshooting](#troubleshooting)

---

## 📦 Instalasi

### 1. Clone Repository

```bash
# Clone dari GitHub (setelah push)
git clone https://github.com/YANG_PUNYA_USERNAME/streamhub-refactor.git
cd streamhub-refactor

# Atau pakai kode yang sudah ada
cd /home/sysop/.openclaw/workspace/streamhub-refactor
```

### 2. Install Dependencies

#### System Dependencies (Arch Linux)

```bash
# FFmpeg
sudo pacman -S ffmpeg

# yt-dlp
sudo pacman -S yt-dlp

# Python 3.11+ sudah ada di Arch
python --version  # Harus 3.11+
```

#### Python Dependencies

```bash
# Install di virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## ⚙️ Konfigurasi

### 1. Buat File `.env`

```bash
# Copy dari template
cp .env.example .env

# Edit sesuai kebutuhan
nano .env
```

### 2. Setting Penting di `.env`

```bash
# Konfigurasi Streaming
STREAM_DESTINATION=udp://192.168.200.5:9991  # Ganti IP tujuan
VIDEO_CODEC=libx264
VIDEO_BITRATE=3M

# yt-dlp
YTDL_PATH=/usr/bin/yt-dlp
VIDEO_FORMAT=22
STREAM_ID=demotv

# Logo (opsional)
BROADCAST_LOGO=/path/to/logo.png

# Logging
LOG_FILE=streamhub.log
LOG_LEVEL=INFO
```

### 3. Buat List URL YouTube

```bash
# Buat file JSON
cat > youtube-uhd.json << EOF
[
  "https://www.youtube.com/watch?v=6BWFR_Xg7_c",
  "https://www.youtube.com/watch?v=YLslsZuEaNE"
]
EOF
```

---

## 🎮 Cara Pakai

### Mode 1: Quick Start (Paling Gampang)

```bash
# Jalankan script quickstart
./quickstart.sh
```

Script ini akan:
- ✅ Cek dependencies (FFmpeg, yt-dlp, Python)
- ✅ Create `.env` dari template
- ✅ Install dependencies
- ✅ Validasi konfigurasi
- ✅ Tanyakan mau mode apa

---

### Mode 2: Legacy Mode (Sama Seperti multi.py Asli)

**Untuk behavior sama persis dengan kode lama:**

```bash
# Activate virtual environment
source .venv/bin/activate

# Jalankan legacy migrator
python legacy_migrator.py
```

**Fitur yang preserved:**
- ✅ Animated logo overlay
- ✅ Squeeze effect
- ✅ Parallel processing
- ✅ Same FFmpeg parameters
- ✅ Same output format

---

### Mode 3: New Architecture (Untuk Custom)

```bash
# Activate virtual environment
source .venv/bin/activate

# Validasi dulu
python main.py --validate-only

# Kalau valid, start streaming
python main.py --config youtube-uhd.json
```

---

### Mode 4: Single URL Testing

**Test satu URL saja:**

```python
# Buka Python REPL
python

from legacy_migrator import LegacyStreamMigrator

migrator = LegacyStreamMigrator()
success = migrator.run_single("https://www.youtube.com/watch?v=6BWFR_Xg7_c")

print(f"Success: {success}")
```

---

## 📚 Contoh Penggunaan

### Contoh 1: Stream Satu YouTube ke UDP

```python
from config.settings import StreamConfig, YtDlpConfig
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from utils.logger import StandardLogger

# Setup
logger = StandardLogger()
stream_config = StreamConfig(
    destination="udp://192.168.200.5:9991",
    video_bitrate="5M"
)

# Create components
downloader = YtDlpSource(YtDlpConfig.from_env())
streamer = FFmpegStreamer(stream_config)

# Download & Stream
url = "https://www.youtube.com/watch?v=6BWFR_Xg7_c"
yt_process = downloader.get_stream(url)
ffmpeg_process = streamer.process_stream(
    yt_process.stdout,
    stream_config.destination
)

# Tunggu selesai
ffmpeg_process.wait()
```

---

### Contoh 2: Batch Processing dengan Filter

```python
from core.processor import StreamProcessor
from filters.video_filters import FilterChain, ScaleFilter, LogoOverlayFilter

# Setup
processor = StreamProcessor(downloader, streamer, logger)

# Add filters
chain = FilterChain()
chain.add_filter(ScaleFilter(1920, 1080))
chain.add_filter(LogoOverlayFilter("/path/to/logo.png"))

streamer.apply_filters({"custom": chain.build_filter_string()})

# Load URLs
import json
with open("youtube-uhd.json") as f:
    urls = json.load(f)

# Process batch (parallel)
results = processor.process_batch(
    urls=urls,
    destination="udp://192.168.200.5:9991",
    parallel=True
)

# Check results
print(f"Success: {results['success']}/{results['total']}")
print(f"Failed: {results['failed']}")
```

---

### Contoh 3: Custom Configuration

```python
import os
from config.settings import StreamConfig, FilterConfig

# Override via environment
os.environ["STREAM_DESTINATION"] = "rtmp://example.com/live"
os.environ["VIDEO_BITRATE"] = "8M"
os.environ["VIDEO_CODEC"] = "libx265"

# Load from environment
config = StreamConfig.from_env()

print(f"Destination: {config.destination}")
print(f"Bitrate: {config.video_bitrate}")
```

---

### Contoh 4: Filter Custom

```python
from filters.video_filters import FilterChain, ScaleFilter, FormatFilter

# Create custom filter chain
chain = FilterChain()
chain.add_filter(ScaleFilter(1280, 720))  # Resize to 720p
chain.add_filter(FormatFilter("yuv420p"))  # Ensure compatibility

# Apply to streamer
streamer.apply_filters({"custom": chain.build_filter_string()})

# Start processing
processor.process_single(url, destination)
```

---

## 🧪 Testing

### Run All Tests

```bash
source .venv/bin/activate

# Cara gampang
./run_tests.sh

# Atau langsung pytest
pytest -v

# Dengan coverage
pytest --cov=. --cov-report=html
firefox htmlcov/index.html
```

### Test Specific Module

```bash
# Test config saja
pytest tests/test_config.py -v

# Test validators
pytest tests/test_validators.py -v

# Test filters
pytest tests/test_filters.py -v

# Test core modules
pytest tests/test_core.py -v
```

---

## 🔧 Troubleshooting

### Problem 1: "FFmpeg not found"

**Solution:**
```bash
# Install FFmpeg
sudo pacman -S ffmpeg

# Cek installation
ffmpeg -version
```

---

### Problem 2: "yt-dlp not found"

**Solution:**
```bash
# Install yt-dlp
sudo pacman -S yt-dlp

# Atau via pip
pip install yt-dlp

# Update ke latest version
yt-dlp --update-to latest
```

---

### Problem 3: "Module not found"

**Solution:**
```bash
# Make sure virtual environment activated
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

### Problem 4: "Permission denied" saat streaming

**Solution:**
```bash
# Make scripts executable
chmod +x quickstart.sh
chmod +x run_tests.sh
chmod +x legacy_migrator.py
```

---

### Problem 5: Logo file not found

**Solution:**
```bash
# Check path di .env
BROADCAST_LOGO=/full/path/to/logo.png

# Atau jalankan tanpa logo
# Di code: set enable_logo=False
```

---

### Problem 6: UDP destination tidak bisa diakses

**Solution:**
```bash
# Check firewall
sudo firewall-cmd --add-port=9991/udp --permanent
sudo firewall-cmd --reload

# Atau ganti ke TCP
STREAM_DESTINATION=tcp://192.168.200.5:9999
```

---

## 📊 Monitoring

### Cek Log

```bash
# Log file (sesuai setting di .env)
tail -f streamhub.log

# Atau jalankan dengan verbose output
python main.py --config youtube-uhd.json --log-level DEBUG
```

### Cek Active Streams

```python
from core.processor import StreamProcessor

processor = StreamProcessor(downloader, streamer, logger)
# ... process some URLs ...

# Cek jumlah active streams
count = processor.get_active_streams_count()
print(f"Active streams: {count}")
```

---

## 🎯 Tips & Tricks

### Tip 1: Start Small

Test satu URL dulu sebelum batch:

```bash
# Buat file test.json dengan 1 URL
echo '["https://www.youtube.com/watch?v=6BWFR_Xg7_c"]' > test.json

# Test
python main.py --config test.json
```

---

### Tip 2: Use Validate Mode

Sebelum streaming, validasi dulu:

```bash
python main.py --validate-only
```

Output:
```
✓ Valid URLs: 2
✓ Destination: udp://192.168.200.5:9991
✓ yt-dlp: Available
✓ FFmpeg: Available
```

---

### Tip 3: Adjust Quality

Di `.env`:

```bash
# Low quality (hemat bandwidth)
VIDEO_BITRATE=1M
VIDEO_FORMAT=18

# Medium quality
VIDEO_BITRATE=3M
VIDEO_FORMAT=22

# High quality
VIDEO_BITRATE=8M
VIDEO_FORMAT=137
```

---

### Tip 4: Parallel vs Sequential

```python
# Parallel (lebih cepat, tapi lebih berat)
results = processor.process_batch(urls, dest, parallel=True)

# Sequential (lebih stabil, satu per satu)
results = processor.process_batch(urls, dest, parallel=False)
```

---

### Tip 5: Graceful Shutdown

```python
import signal

def signal_handler(signum, frame):
    print("Shutting down...")
    processor.stop_all()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
```

---

## 📖 Referensi Lengkap

- **README.md** - Dokumentasi lengkap arsitektur
- **MIGRATION.md** - Guide migrasi dari kode lama
- **TESTING.md** - Guide testing
- **CHANGELOG.md** - Version history
- **CONTRIBUTING.md** - Cara kontribusi

---

## ✅ Checklist Sebelum Pakai

- [ ] FFmpeg terinstall
- [ ] yt-dlp terinstall
- [ ] Python 3.11+ terinstall
- [ ] Virtual environment activated
- [ ] Dependencies terinstall (`pip install -r requirements.txt`)
- [ ] `.env` file configured
- [ ] `youtube-uhd.json` created
- [ ] Tests pass (`./run_tests.sh`)
- [ ] Validasi sukses (`python main.py --validate-only`)

---

## 🚀 Quick Start Command

```bash
# One command untuk semuanya
./quickstart.sh

# Atau manual
source .venv/bin/activate
python main.py --config youtube-uhd.json
```

---

**Selamat streaming! 🎥**
