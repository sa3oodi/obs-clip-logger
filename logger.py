import obspython as obs
import datetime
import os
import time

# Global variables
hotkey_id = obs.OBS_INVALID_HOTKEY_ID
log_file_path = ""
stream_start_time = None
record_start_time = None
current_recording_filename = None  # Store the actual recording filename

def script_description():
    return """
    <h2>OBS Clip Timestamp Logger</h2>
    <p>This script logs timestamps when you press a hotkey during streaming or recording.</p>
    <p>Features:</p>
    <ul>
        <li>Logs current time and OBS session duration</li>
        <li>Works with streaming, recording, or both</li>
        <li>Customizable hotkey</li>
        <li>Saves to a text file with separators</li>
        <li>Shows actual recording filename</li>
        <li>Beautiful square boxes for each clip mark</li>
    </ul>
    """

def script_properties():
    props = obs.obs_properties_create()
    
    # Log file path
    obs.obs_properties_add_path(props, "log_file", "Log File Path", 
                                obs.OBS_PATH_FILE_SAVE, "Text Files (*.txt)", None)
    
    # Hotkey
    obs.obs_properties_add_text(props, "hotkey_text", "Hotkey (for display)", obs.OBS_TEXT_DEFAULT)
    
    return props

def script_defaults(settings):
    # Set default log file path to OBS config directory
    default_path = os.path.join(os.path.expanduser("~"), "Documents", "obs_clip_timestamps.txt")
    obs.obs_data_set_default_string(settings, "log_file", default_path)
    obs.obs_data_set_default_string(settings, "hotkey_text", "F12")

def script_update(settings):
    global log_file_path
    log_file_path = obs.obs_data_get_string(settings, "log_file")

def script_load(settings):
    global hotkey_id
    
    # Register hotkey
    hotkey_id = obs.obs_hotkey_register_frontend("clip_logger_hotkey", 
                                                 "Log Clip Timestamp", 
                                                 log_timestamp_callback)
    
    # Load hotkey from settings
    hotkey_save_array = obs.obs_data_get_array(settings, "clip_logger_hotkey")
    obs.obs_hotkey_load(hotkey_id, hotkey_save_array)
    obs.obs_data_array_release(hotkey_save_array)
    
    # Register frontend event callbacks
    obs.obs_frontend_add_event_callback(frontend_event_callback)

def script_save(settings):
    global hotkey_id
    
    # Save hotkey
    hotkey_save_array = obs.obs_hotkey_save(hotkey_id)
    obs.obs_data_set_array(settings, "clip_logger_hotkey", hotkey_save_array)
    obs.obs_data_array_release(hotkey_save_array)

def script_unload():
    global hotkey_id
    obs.obs_hotkey_unregister(hotkey_id)
    obs.obs_frontend_remove_event_callback(frontend_event_callback)

def get_recording_filename_on_start():
    """Get the recording filename when recording starts"""
    try:
        # Get recording output
        output = obs.obs_frontend_get_recording_output()
        if not output:
            return None
        
        # Get output settings
        settings = obs.obs_output_get_settings(output)
        if not settings:
            obs.obs_output_release(output)
            return None
        
        # Get filename from settings
        filename = obs.obs_data_get_string(settings, "filename")
        
        # Clean up
        obs.obs_data_release(settings)
        obs.obs_output_release(output)
        
        if filename:
            # Extract just the filename from the full path
            return os.path.basename(filename)
        
        # If we can't get the filename from settings, generate it based on recording start time
        if record_start_time:
            start_datetime = datetime.datetime.fromtimestamp(record_start_time)
            formatted_name = start_datetime.strftime("%Y-%m-%d %H-%M-%S")
            return f"{formatted_name}.mp4"
        
        return None
        
    except Exception as e:
        print(f"Error getting recording filename: {e}")
        return None

def frontend_event_callback(event):
    """Handle OBS frontend events to track start times"""
    global stream_start_time, record_start_time, current_recording_filename
    
    if event == obs.OBS_FRONTEND_EVENT_STREAMING_STARTED:
        stream_start_time = time.time()
        print("📺 Stream started - tracking time")
    elif event == obs.OBS_FRONTEND_EVENT_STREAMING_STOPPED:
        stream_start_time = None
        print("📺 Stream stopped")
    elif event == obs.OBS_FRONTEND_EVENT_RECORDING_STARTED:
        record_start_time = time.time()
        # Capture the actual filename when recording starts
        current_recording_filename = get_recording_filename_on_start()
        print(f"🔴 Recording started - tracking time")
        if current_recording_filename:
            print(f"   📁 Recording to: {current_recording_filename}")
    elif event == obs.OBS_FRONTEND_EVENT_RECORDING_STOPPED:
        record_start_time = None
        current_recording_filename = None  # Clear filename when recording stops
        print("🔴 Recording stopped")

def format_duration_seconds(duration_seconds):
    """Convert duration from seconds to readable format"""
    if duration_seconds <= 0:
        return "00:00:00"
    
    hours = int(duration_seconds // 3600)
    minutes = int((duration_seconds % 3600) // 60)
    seconds = int(duration_seconds % 60)
    
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def get_obs_status():
    """Get current OBS streaming and recording status"""
    global stream_start_time, record_start_time
    
    # Check streaming status
    is_streaming = obs.obs_frontend_streaming_active()
    
    # Check recording status  
    is_recording = obs.obs_frontend_recording_active()
    
    # Calculate durations
    current_time = time.time()
    stream_duration = 0
    record_duration = 0
    
    if is_streaming and stream_start_time:
        stream_duration = current_time - stream_start_time
    
    if is_recording and record_start_time:
        record_duration = current_time - record_start_time
    
    return {
        'streaming': is_streaming,
        'recording': is_recording,
        'stream_duration': stream_duration,
        'record_duration': record_duration
    }

def create_clip_box(timestamp, recording_filename, status):
    """Create a formatted box for each clip mark"""
    box_width = 70
    
    # Top border
    log_entry = f"\n┌{'─' * (box_width - 2)}┐\n"
    
    # Title line
    title = f"🎬 CLIP MARKED: {timestamp}"
    padding = max(0, box_width - len(title) - 4)
    log_entry += f"│ {title}{' ' * padding} │\n"
    
    # Recording file line (if recording)
    if recording_filename and status['recording']:
        file_line = f"📁 FILE: {recording_filename}"
        padding = max(0, box_width - len(file_line) - 4)
        log_entry += f"│ {file_line}{' ' * padding} │\n"
    
    # Separator line
    log_entry += f"├{'─' * (box_width - 2)}┤\n"
    
    # Status and timing information
    if status['streaming'] and status['recording']:
        stream_time = format_duration_seconds(status['stream_duration'])
        record_time = format_duration_seconds(status['record_duration'])
        
        stream_line = f"📺 STREAM: {stream_time}"
        padding = max(0, box_width - len(stream_line) - 4)
        log_entry += f"│ {stream_line}{' ' * padding} │\n"
        
        record_line = f"🔴 RECORD: {record_time}"
        padding = max(0, box_width - len(record_line) - 4)
        log_entry += f"│ {record_line}{' ' * padding} │\n"
        
        status_line = "📊 STATUS: LIVE + RECORDING"
        padding = max(0, box_width - len(status_line) - 4)
        log_entry += f"│ {status_line}{' ' * padding} │\n"
        
    elif status['streaming']:
        stream_time = format_duration_seconds(status['stream_duration'])
        
        stream_line = f"📺 STREAM: {stream_time}"
        padding = max(0, box_width - len(stream_line) - 4)
        log_entry += f"│ {stream_line}{' ' * padding} │\n"
        
        status_line = "📊 STATUS: LIVE ONLY"
        padding = max(0, box_width - len(status_line) - 4)
        log_entry += f"│ {status_line}{' ' * padding} │\n"
        
    elif status['recording']:
        record_time = format_duration_seconds(status['record_duration'])
        
        record_line = f"🔴 RECORD: {record_time}"
        padding = max(0, box_width - len(record_line) - 4)
        log_entry += f"│ {record_line}{' ' * padding} │\n"
        
        status_line = "📊 STATUS: RECORDING ONLY"
        padding = max(0, box_width - len(status_line) - 4)
        log_entry += f"│ {status_line}{' ' * padding} │\n"
        
    else:
        status_line = "⏸️ STATUS: NOT STREAMING OR RECORDING"
        padding = max(0, box_width - len(status_line) - 4)
        log_entry += f"│ {status_line}{' ' * padding} │\n"
    
    # Bottom border
    log_entry += f"└{'─' * (box_width - 2)}┘\n"
    
    return log_entry

def log_timestamp_callback(pressed):
    """Callback function when hotkey is pressed"""
    if not pressed:
        return
    
    global log_file_path, current_recording_filename
    
    if not log_file_path:
        print("❌ No log file path set!")
        return
    
    # Get OBS status
    status = get_obs_status()
    
    # Get current time
    current_time = datetime.datetime.now()
    timestamp_str = current_time.strftime("%Y-%m-%d %H:%M:%S")
    
    # Use the stored recording filename (captured when recording started)
    recording_filename = current_recording_filename if status['recording'] else None
    
    # Create the formatted box
    log_entry = create_clip_box(timestamp_str, recording_filename, status)
    
    # Write to file
    try:
        # Handle case where log_file_path might be just a filename
        if log_file_path and os.path.dirname(log_file_path):
            os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
        
        # Check if file exists, if not create header
        file_exists = os.path.exists(log_file_path)
        
        with open(log_file_path, "a", encoding="utf-8") as f:
            if not file_exists:
                header_box = f"┌{'─' * 68}┐\n"
                header_box += f"│{' ' * 18}OBS CLIP LOGGER{' ' * 18} │\n"
                header_box += f"│{' ' * 10}Started: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{' ' * 10} │\n"
                header_box += f"└{'─' * 68}┘\n"
                f.write(header_box)
            f.write(log_entry)
        
        print(f"✅ Clip logged at {timestamp_str}")
        if recording_filename and status['recording']:
            print(f"   📁 File: {recording_filename}")
        if status['streaming'] or status['recording']:
            if status['streaming']:
                print(f"   📺 Stream: {format_duration_seconds(status['stream_duration'])}")
            if status['recording']:
                print(f"   🔴 Record: {format_duration_seconds(status['record_duration'])}")
        else:
            print("   ⚠️ OBS not streaming or recording")
            
    except Exception as e:
        print(f"❌ Error writing to log file: {e}")