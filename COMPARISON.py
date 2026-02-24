"""
Side-by-side comparison: Original multi.py vs New SOLID Architecture
"""

# ============================================================================
# BEFORE: Original multi.py (145 lines, single file)
# ============================================================================

"""
Key issues with original code:
1. Everything in one file (violation of SRP)
2. Hardcoded configuration
3. No error handling
4. No type hints
5. Hard to test
6. Magic numbers and strings
"""

# Example from original multi.py:
import json, subprocess, urllib.request, ffmpeg, threading, time
from subprocess import TimeoutExpired

def process():
    # Hardcoded configuration
    destination = 'udp://192.168.200.5:9991'
    keyint = 'keyint=24:min-keyint=24:no-scenecut'
    vfilter = "scale=1280:-1,format=yuv420p"
    video_output = 'mpegts'
    video_format = "22"
    
    broadcast_logo = "/home/velolab/defa/defa.png"  # Hardcoded path
    add_logo = "/home/velolab/defa/add_logotv2.png"
    
    # Magic strings for filters
    broadcast_logo_set = "[1:v]setpts=PTS-STARTPTS[bg]; [0:v]setpts=PTS-STARTPTS, \
        scale=-1:'if(lte(t,2),ih,if(between(t,2,3),ih-ih*.250*abs(sin((t-2)*4*PI/8)),..."
    
    # Load JSON
    json_data = get_json("youtube-uhd.json")
    
    # Manual loop
    for i in range(len(json_data)):
        # Direct subprocess call - no error handling
        _youtube_process = subprocess.Popen((
            '/usr/local/bin/yt-dlp',
            '-f', video_format,
            json_data[i],
            '--reject-title', stream_id
        ), stdout=subprocess.PIPE)
        
        # Direct subprocess call - no error handling
        _ffmpeg_process = subprocess.Popen((
            'ffmpeg',
            '-re', '-i', '-',
            '-vcodec', 'libx264',
            '-f', video_output,
            destination
        ), stdin=_youtube_process.stdout)


# ============================================================================
# AFTER: New SOLID Architecture (1,275 lines, 16 modules)
# ============================================================================

"""
Key improvements:
1. Single Responsibility Principle (SRP)
2. Configuration via environment variables
3. Comprehensive error handling
4. Full type hints
5. Testable with mocks
6. No magic numbers
"""

# Example from new architecture:
from config.settings import StreamConfig, YtDlpConfig
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from core.processor import StreamProcessor
from filters.video_filters import AnimatedLogoFilter
from utils.logger import StandardLogger

# Configuration from environment (flexible!)
stream_config = StreamConfig.from_env()
ytdlp_config = YtDlpConfig.from_env()

# Create components (dependency injection)
downloader = YtDlpSource(ytdlp_config)
streamer = FFmpegStreamer(stream_config)
logger = StandardLogger()

# Add filters using classes (extensible!)
logo_filter = AnimatedLogoFilter(
    logo_path=stream_config.broadcast_logo,
    x="main_w*0",
    y="main_h*0"
)
streamer.apply_filters({"logo": logo_filter.build_filter_string()})

# Orchestrate with error handling
processor = StreamProcessor(downloader, streamer, logger)
results = processor.process_batch(
    urls=json_data,
    destination=stream_config.destination,
    parallel=True
)

# Check results
logger.info(f"Success: {results['success']}/{results['total']}")


# ============================================================================
# COMPARISON TABLE
# ============================================================================

"""
| Aspect | Original (multi.py) | New (SOLID) |
|--------|---------------------|--------------|
| **Lines of code** | 145 (1 file) | 1,275 (16 files) |
| **Configuration** | Hardcoded | Environment variables |
| **Error handling** | None | Comprehensive |
| **Type hints** | None | Full coverage |
| **Testing** | Not possible | Mock-friendly |
| **Extensibility** | Edit core code | Add modules |
| **Logging** | print() statements | Structured logger |
| **Validation** | None | URL/config validators |
| **Documentation** | Minimal | Docstrings + guides |
| **Maintainability** | Low | High |
"""

# ============================================================================
# CODE COMPARISON: Specific Tasks
# ============================================================================

# ============================================================================
# TASK 1: Configuration
# ============================================================================

# BEFORE: Hardcoded values
destination = 'udp://192.168.200.5:9991'
video_format = "22"
stream_id = 'demotv'
broadcast_logo = "/home/velolab/defa/defa.png"

# AFTER: Configuration from environment
import os
stream_config = StreamConfig(
    destination=os.getenv("STREAM_DESTINATION", "udp://192.168.200.5:9991"),
    video_format=os.getenv("VIDEO_FORMAT", "22"),
    stream_id=os.getenv("STREAM_ID", "demotv")
)

# ============================================================================
# TASK 2: Download YouTube Video
# ============================================================================

# BEFORE: Direct subprocess call
_youtube_process = subprocess.Popen((
    '/usr/local/bin/yt-dlp',
    '-f', video_format,
    '-o', '-',
    url
), stdout=subprocess.PIPE)

# AFTER: Abstracted through interface
downloader = YtDlpSource(ytdlp_config)
yt_process = downloader.get_stream(url)

# Benefits:
# - Easy to mock for testing
# - Can swap YtDLP with other downloaders
# - Error handling built-in
# - Binary validation on init

# ============================================================================
# TASK 3: Apply Video Filters
# ============================================================================

# BEFORE: Complex hardcoded string
broadcast_logo_set = (
    "[1:v]setpts=PTS-STARTPTS[bg]; "
    "[0:v]setpts=PTS-STARTPTS, "
    "scale=-1:'if(lte(t,2),ih,if(between(t,2,3),ih-ih*.250*abs(sin((t-2)*4*PI/8)),..."
)
subprocess.Popen(['ffmpeg', '-filter_complex', broadcast_logo_set, ...])

# AFTER: Clean, testable filter class
from filters.video_filters import AnimatedLogoFilter

logo_filter = AnimatedLogoFilter(
    logo_path=broadcast_logo,
    x="main_w*0",
    y="main_h*0"
)
streamer.apply_filters({"logo": logo_filter.build_filter_string()})

# Benefits:
# - Validated (checks file exists)
# - Reusable
# - Easy to test
# - Can extend for new filter types

# ============================================================================
# TASK 4: Batch Processing
# ============================================================================

# BEFORE: Manual loop with no error handling
json_data = get_json(file_json)
item_video = len(json_data)

for i in range(item_video):
    _youtube_process = subprocess.Popen(...)
    _ffmpeg_process = subprocess.Popen(...)
    # No error handling
    # No result tracking
    # No cleanup

# AFTER: Orchestrated processing with full error handling
processor = StreamProcessor(downloader, streamer, logger)

results = processor.process_batch(
    urls=json_data,
    destination=destination,
    parallel=True  # Can switch to sequential
)

# Results tracking
print(f"Success: {results['success']}")
print(f"Failed: {results['failed']}")
print(f"Total: {results['total']}")

# Automatic cleanup
processor.wait_for_completion()
processor.stop_all()

# ============================================================================
# TASK 5: Logging
# ============================================================================

# BEFORE: print statements
print("Error!")
print(item_video)

# AFTER: Structured logging
logger.info(f"Processing {len(urls)} URLs")
logger.error("Failed to process URL", exception=e)
logger.debug(f"Filter applied: {filter_string}")

# Benefits:
# - Log levels (DEBUG, INFO, WARNING, ERROR)
# - File output option
# - Exception tracking
# - Timestamps

# ============================================================================
# TASK 6: Validation
# ============================================================================

# BEFORE: No validation
json_data = get_json(file_json)
# Could be invalid JSON, invalid URLs, missing file, etc.

# AFTER: Full validation
from utils.validators import URLValidator, ConfigValidator

# Validate URLs
validation = URLValidator.validate_urls(urls)
if validation['invalid']:
    logger.warning(f"Skipping invalid URLs: {validation['invalid']}")

# Validate configuration
if not ConfigValidator.validate_destination(destination):
    raise ValueError(f"Invalid destination: {destination}")

if not ConfigValidator.validate_file_path(logo_path):
    raise FileNotFoundError(f"Logo not found: {logo_path}")

# ============================================================================
# MIGRATION PATH
# ============================================================================

"""
Option 1: Drop-in Replacement (Easy)
- Use legacy_migrator.py
- Preserves all original behavior
- Zero code changes needed

Option 2: Gradual Migration (Recommended)
- Start with new components
- Keep old config format
- Migrate piece by piece

Option 3: Full Rewrite (Best for new features)
- Start from scratch with new architecture
- Add only features you need
- Full test coverage
"""

# ============================================================================
# REAL-WORLD EXAMPLE
# ============================================================================

"""
Scenario: Add a new video filter

Original (multi.py):
1. Edit broadcast_logo_set string directly
2. Risk breaking existing filter
3. No validation
4. Hard to test

New (SOLID):
1. Create new filter class implementing Filter interface
2. Add validation logic
3. Test independently
4. Use without touching existing code

Example:
"""

class MyCustomFilter(Filter):
    """My custom video filter."""
    
    def __init__(self, param1: str, param2: int):
        self.param1 = param1
        self.param2 = param2
    
    def build_filter_string(self) -> str:
        return f"custom_filter={self.param1}:size={self.param2}"
    
    def validate(self) -> bool:
        return self.param2 > 0

# Use it
custom_filter = MyCustomFilter("value", 100)
streamer.apply_filters({"custom": custom_filter.build_filter_string()})

# ============================================================================
# SUMMARY
# ============================================================================

"""
Key Takeaways:

1. **Separation of Concerns**: Each class has ONE job
2. **Configuration Flexibility**: Change settings without code changes
3. **Testability**: Mock components for unit testing
4. **Extensibility**: Add features without modifying core code
5. **Error Handling**: Catch and log errors properly
6. **Type Safety**: Catch bugs at development time
7. **Documentation**: Clear interfaces and usage examples

Migration Effort: LOW
Risk: LOW
Benefit: HIGH
"""

# ============================================================================
# END OF COMPARISON
# ============================================================================
