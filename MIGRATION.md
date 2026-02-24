# Migration Guide: multi.py → SOLID Architecture

This guide shows how to migrate from the original `multi.py` to the new SOLID-based architecture.

## 📊 What Changed?

### Original Code Structure (multi.py - 145 lines)

```python
# Everything in ONE file:
- Configuration (hardcoded)
- yt-dlp subprocess call
- FFmpeg subprocess call
- Filter logic
- Thread management
- No error handling
```

### New Architecture (~1,275 lines, 16 modules)

```
├── config/settings.py      → Configuration management
├── core/
│   ├── downloader.py       → YtDlp wrapper (SRP)
│   ├── streamer.py         → FFmpeg wrapper (SRP)
│   └── processor.py        → Orchestration (SRP)
├── filters/video_filters.py → Filter implementations (OCP)
├── messaging/zmq_client.py  → ZMQ abstraction (DIP)
└── utils/
    ├── logger.py           → Logging (SRP)
    └── validators.py       → Validation (SRP)
```

---

## 🔄 Migration Examples

### Example 1: Simple Streaming

#### Before (multi.py)
```python
# Hardcoded values
destination = 'udp://192.168.200.5:9991'
video_url = "https://www.youtube.com/watch?v=72a27aLQ5B8"

# Direct subprocess call
_youtube_process = subprocess.Popen((
    '/usr/local/bin/yt-dlp',
    '-f', '22',
    '-o', '-',
    video_url
), stdout=subprocess.PIPE)

_ffmpeg_process = subprocess.Popen((
    'ffmpeg',
    '-re', '-i', '-',
    '-vcodec', 'libx264',
    '-f', 'mpegts',
    destination
), stdin=_youtube_process.stdout)
```

#### After (New Architecture)
```python
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from config.settings import StreamConfig

# Configure via environment
stream_config = StreamConfig.from_env()

# Create components
downloader = YtDlpSource()
streamer = FFmpegStreamer(stream_config)

# Stream
yt_process = downloader.get_stream(video_url)
ffmpeg_process = streamer.process_stream(
    yt_process.stdout,
    stream_config.destination
)
```

---

### Example 2: With Logo Overlay

#### Before (multi.py)
```python
# Complex hardcoded filter string
broadcast_logo_set = (
    "[1:v]setpts=PTS-STARTPTS[bg]; "
    "[0:v]setpts=PTS-STARTPTS, "
    "scale=-1:'if(lte(t,2),ih,if(between(t,2,3),ih-ih*.250*abs(sin((t-2)*4*PI/8)),..."
)

# Pass to FFmpeg
subprocess.Popen((
    'ffmpeg',
    '-i', broadcast_logo,
    '-filter_complex', broadcast_logo_set,
    ...
))
```

#### After (New Architecture)
```python
from filters.video_filters import AnimatedLogoFilter

# Create filter
logo_filter = AnimatedLogoFilter(
    logo_path="/path/to/logo.png",
    x="main_w*0",
    y="main_h*0"
)

# Apply to streamer
streamer.apply_filters({
    "logo": logo_filter.build_filter_string()
})
```

---

### Example 3: Batch Processing

#### Before (multi.py)
```python
# Manual loop
json_data = get_json(file_json)
item_video = len(json_data)

for i in range(item_video):
    _youtube_process = subprocess.Popen(...)
    _ffmpeg_process = subprocess.Popen(...)
```

#### After (New Architecture)
```python
from core.processor import StreamProcessor

# Create processor
processor = StreamProcessor(downloader, streamer, logger)

# Process batch (parallel or sequential)
results = processor.process_batch(
    urls=json_data,
    destination=stream_config.destination,
    parallel=True
)

# Check results
print(f"Success: {results['success']}/{results['total']}")
```

---

## 🛠️ Step-by-Step Migration

### Step 1: Setup Environment

```bash
# Copy old config format
cp ../streamhub/factory/youtube-uhd.json .

# Create .env from example
cp .env.example .env

# Edit .env with your settings
nano .env
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run Legacy Migrator

The `legacy_migrator.py` file replicates exact `multi.py` behavior:

```bash
# Run with legacy features enabled
python legacy_migrator.py
```

This preserves:
- ✅ Animated logo overlay
- ✅ Squeeze effects
- ✅ Parallel processing
- ✅ Same command-line arguments
- ✅ Same output destination

### Step 4: Gradual Migration

#### Option A: Drop-in Replacement
```python
# Use legacy_migrator.py as-is
from legacy_migrator import LegacyStreamMigrator

migrator = LegacyStreamMigrator(config_file="youtube-uhd.json")
migrator.start_streaming()
```

#### Option B: Custom Implementation
```python
# Use only components you need
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer

downloader = YtDlpSource()
streamer = FFmpegStreamer()

# Customize as needed
streamer.apply_filters({"custom": "scale=1920:1080"})
```

---

## 📋 Feature Mapping

| Feature | Old (multi.py) | New (SOLID) |
|---------|----------------|-------------|
| YouTube download | `subprocess.Popen(yt-dlp)` | `YtDlpSource.get_stream()` |
| FFmpeg streaming | `subprocess.Popen(ffmpeg)` | `FFmpegStreamer.process_stream()` |
| Logo overlay | Hardcoded filter string | `AnimatedLogoFilter` class |
| Batch processing | Manual `for` loop | `StreamProcessor.process_batch()` |
| Configuration | Hardcoded variables | `StreamConfig.from_env()` |
| Error handling | None | Exception handling + logging |
| Testing | Not possible | Mock-friendly interfaces |

---

## 🧪 Testing Migration

### Test with Single URL

```python
from legacy_migrator import LegacyStreamMigrator

migrator = LegacyStreamMigrator()
success = migrator.run_single("https://www.youtube.com/watch?v=6BWFR_Xg7_c")
print(f"Success: {success}")
```

### Validate Without Streaming

```bash
python main.py --validate-only
```

---

## ⚠️ Important Notes

### Breaking Changes

1. **Configuration format**:
   - Old: Hardcoded in Python
   - New: Environment variables (.env)

2. **Error handling**:
   - Old: Silent failures
   - New: Raises exceptions with logging

3. **Process management**:
   - Old: Manual subprocess handling
   - New: Automatic cleanup via context managers

### Preserved Behavior

✅ Same FFmpeg parameters
✅ Same yt-dlp options
✅ Same filter logic (including animation)
✅ Same parallel processing
✅ Same output format

---

## 🚀 Next Steps After Migration

1. **Enable new features**:
   ```python
   # Add monitoring
   from utils.monitoring import StreamMonitor
   
   monitor = StreamMonitor(processor)
   monitor.start()
   ```

2. **Add tests**:
   ```bash
   pytest tests/test_migrator.py
   ```

3. **Customize filters**:
   ```python
   # Create custom filter
   from filters.video_filters import Filter
   
   class CustomFilter(Filter):
       def build_filter_string(self):
           return "custom_filter=value"
   ```

---

## 📞 Troubleshooting

### Issue: Logo file not found

**Solution**: Update path in .env
```bash
BROADCAST_LOGO=/correct/path/to/logo.png
```

### Issue: yt-dlp not found

**Solution**: Set correct path in .env
```bash
YTDL_PATH=/usr/local/bin/yt-dlp
```

### Issue: Permission denied

**Solution**: Make scripts executable
```bash
chmod +x legacy_migrator.py main.py
```

---

## 🎯 Summary

| What You Gain | How |
|---------------|-----|
| Maintainability | Modular code, single responsibility |
| Testability | Mock-friendly interfaces |
| Flexibility | Plugin-based filters |
| Reliability | Error handling + logging |
| Scalability | Easy to extend |

**Migration complexity**: LOW - Most changes are configuration-based
**Time to migrate**: ~30 minutes for basic setup
**Risk**: LOW - Can run both in parallel during transition
