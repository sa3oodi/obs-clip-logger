# OBS Clip Timestamp Logger

A Python script for OBS Studio that allows you to log timestamps and recording information when you press a hotkey during streaming or recording sessions. Perfect for marking important moments that you want to clip later!

## Features

- 🎬 **Hotkey Activation**: Press a customizable hotkey to instantly log timestamps
- 📁 **Recording Filename Tracking**: Shows the actual recording filename for easy file identification
- ⏱️ **Duration Tracking**: Displays current stream and recording durations
- 📊 **Multi-Mode Support**: Works with streaming, recording, or both simultaneously
- 📝 **Beautiful Formatting**: Creates organized box-formatted entries in your log file
- 🔄 **Real-time Status**: Shows current OBS status (streaming/recording/idle)

## Output Example

```
┌──────────────────────────────────────────────────────────────────┐
│                           OBS CLIP LOGGER                        │
│                   Started: 2025-08-12 14:30:00                   │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 🎬 CLIP MARKED: 2025-08-12 15:03:14                             │
│ 📁 FILE: 2025-08-12 14-45-23.mp4                                │
├──────────────────────────────────────────────────────────────────┤
│ 📺 STREAM: 01:16:47                                             │
│ 🔴 RECORD: 01:10:49                                             │
│ 📊 STATUS: LIVE + RECORDING                                     │
└──────────────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- OBS Studio (latest version recommended)
- OBS Python scripting enabled

### Setup Steps

1. **Download the Script**
   - Save the [`logger.py`](logger.py) file to your computer

2. **Add Script to OBS**
   - Open OBS Studio
   - Go to `Tools` → `Scripts`
   - Click the `+` button (Add Scripts)
   - Browse and select the [`logger.py`](logger.py) file

3. **Configure Settings**
   - **Log File Path**: Set where you want to save your clip timestamps
     - Default: `Documents/obs_clip_timestamps.txt`
   - **Hotkey**: Click in the hotkey field and press your desired key combination
     - Example: `F12`, `Ctrl+Shift+C`, etc.

## Usage

1. **Start Recording/Streaming** in OBS
2. **Press your configured hotkey** whenever you want to mark a clip moment
3. **Check your log file** to see all the timestamps with recording filenames

### Use Cases

- **Gaming**: Mark epic moments, funny clips, or highlights
- **Tutorials**: Mark important sections or mistakes to edit out
- **Live Streams**: Mark subscriber alerts, donations, or funny moments
- **Meetings/Presentations**: Mark key discussion points or action items

## Configuration Options

### Log File Path
- Choose any location for your timestamp log file
- Supports `.txt` format
- Creates directories automatically if they don't exist

### Hotkey Customization
- Any single key: `F12`, `Space`, `Enter`
- Key combinations: `Ctrl+Shift+C`, `Alt+M`, etc.
- Function keys: `F1` through `F12`

## How It Works

### Recording Filename Detection
The script captures the actual recording filename when you **start recording**, not when you press the hotkey. This ensures:
- ✅ Consistent filename throughout the recording session
- ✅ Accurate file identification for clipping
- ✅ No confusion with multiple recording sessions

### Duration Tracking
- Tracks stream/recording start times using OBS events
- Calculates real-time durations when hotkey is pressed
- Shows time in `HH:MM:SS` format

### Status Detection
The script automatically detects:
- **Live Only**: When only streaming
- **Recording Only**: When only recording locally
- **Live + Recording**: When doing both simultaneously
- **Idle**: When neither streaming nor recording

## File Structure

```
📁 Your chosen directory/
└── 📄 obs_clip_timestamps.txt
```

## Troubleshooting

### Common Issues

**❌ "No log file path set!"**
- Solution: Configure the log file path in OBS Scripts settings

**❌ Hotkey not working**
- Solution: Make sure the hotkey isn't conflicting with other OBS hotkeys
- Try a different key combination

**❌ Filename shows as "Unknown"**
- Solution: This can happen if OBS recording settings are inaccessible
- The script will fall back to timestamp-based naming

**❌ Script not loading**
- Solution: Make sure you have Python scripting enabled in OBS
- Check OBS Script Log for error messages

### Debug Information

The script provides console output in OBS Script Log:
- Recording start/stop events
- Stream start/stop events
- Successful clip logging
- Error messages

## Advanced Usage

### Multiple Recording Sessions
- Each time you start a new recording, the script captures the new filename
- Previous clips remain associated with their original filenames
- No manual intervention required

### Custom Filename Formats
The script works with any OBS filename format, including:
- `%CCYY-%MM-%DD %hh-%mm-%ss` (2025-08-12 14-30-45)
- `Recording_%CCYY%MM%DD_%hh%mm%ss` (Recording_20250812_143045)
- Custom prefixes and suffixes

## Support

### Requirements
- OBS Studio 27.0+ (recommended)
- Windows/Mac/Linux compatible
- No additional Python packages required

### Contributing
Feel free to submit issues or improvements to enhance the script's functionality.

## License

This script is provided as-is for personal and educational use. Feel free to modify and distribute according to your needs.

---