#!/usr/bin/env python3
"""
Advanced chat log analysis tool focused on recent logs (past hour, past day, etc.)
for debugging and post-analysis of recent testing activities.
"""

import os
import sys
import django
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import argparse
import time

# Add the project directory to the sys.path
sys.path.insert(0, '/Users/amolc/2025/ivybears-chatbot')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.vector_service import vector_db

def parse_timestamp(timestamp: Any) -> Optional[float]:
    """Parse various timestamp formats to Unix timestamp."""
    try:
        if isinstance(timestamp, (int, float)):
            return float(timestamp)
        elif isinstance(timestamp, str):
            # Try ISO format first
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                return dt.timestamp()
            except:
                # Try to parse as float string
                return float(timestamp)
        else:
            return None
    except:
        return None

def is_recent_timestamp(timestamp: Any, hours_back: int = 1) -> bool:
    """Check if a timestamp is within the specified hours."""
    parsed_time = parse_timestamp(timestamp)
    if parsed_time is None:
        return False
    
    current_time = time.time()
    time_diff_hours = (current_time - parsed_time) / 3600  # Convert to hours
    return time_diff_hours <= hours_back

def format_timestamp_human(timestamp: Any) -> str:
    """Format timestamp in human-readable format with relative time."""
    parsed_time = parse_timestamp(timestamp)
    if parsed_time is None:
        return str(timestamp)
    
    dt = datetime.fromtimestamp(parsed_time)
    current_time = time.time()
    time_diff_minutes = (current_time - parsed_time) / 60
    
    if time_diff_minutes < 60:
        relative_time = f"{int(time_diff_minutes)} minutes ago"
    elif time_diff_minutes < 1440:  # 24 hours
        relative_time = f"{int(time_diff_minutes / 60)} hours ago"
    else:
        relative_time = f"{int(time_diff_minutes / 1440)} days ago"
    
    return f"{dt.strftime('%Y-%m-%d %H:%M:%S')} ({relative_time})"

def format_timestamp(timestamp: Any) -> str:
    """Format timestamp in readable format."""
    parsed_time = parse_timestamp(timestamp)
    if parsed_time is None:
        return str(timestamp)
    
    dt = datetime.fromtimestamp(parsed_time)
    return dt.strftime('%Y-%m-%d %H:%M:%S')

def display_message_record(record: Dict[str, Any], index: int, show_relative_time: bool = True) -> None:
    """Display a single message record in a formatted way."""
    print(f"\n{'='*70}")
    print(f"RECORD #{index + 1}")
    print(f"{'='*70}")
    
    # Basic message info
    print(f"Message ID: {record.get('message_id', 'N/A')}")
    print(f"Session ID: {record.get('session_id', 'N/A')[:30]}...")  # Truncate long session IDs
    print(f"Message Type: {record.get('message_type', 'N/A')}")
    print(f"Assistant: {record.get('assist_name', 'N/A')}")
    
    # Language information
    print(f"Language: {record.get('lang', 'N/A')}")
    print(f"Detected Language: {record.get('detected_language', 'N/A')}")
    
    # Content with better formatting
    content = record.get('content', 'N/A')
    if len(content) > 200:
        print(f"Content:\n{content[:200]}...")
    else:
        print(f"Content:\n{content}")
    
    # Query (if available)
    query = record.get('query')
    if query:
        if len(query) > 200:
            print(f"Query:\n{query[:200]}...")
        else:
            print(f"Query:\n{query}")
    
    # Timestamps with relative time
    timestamp = record.get('timestamp')
    if timestamp:
        if show_relative_time:
            print(f"Timestamp: {format_timestamp_human(timestamp)}")
        else:
            print(f"Timestamp: {format_timestamp(timestamp)}")
    
    session_timestamp = record.get('session_timestamp')
    if session_timestamp:
        if show_relative_time:
            print(f"Session Timestamp: {format_timestamp_human(session_timestamp)}")
        else:
            print(f"Session Timestamp: {format_timestamp(session_timestamp)}")
    
    # Performance metrics
    response_time = record.get('response_time')
    if response_time:
        print(f"Response Time: {response_time:.2f}s")
    
    # User context
    ip_address = record.get('ip_address')
    if ip_address:
        print(f"IP Address: {ip_address}")
        
    country = record.get('country')
    if country:
        print(f"Country: {country}")
    
    timezone = record.get('timezone')
    if timezone:
        print(f"Timezone: {timezone}")
    
    # Device/Browser info
    platform = record.get('platform')
    device_type = record.get('device_type')
    os_info = record.get('os_info')
    browser_lang = record.get('browser_lang')
    
    device_info = []
    if platform:
        device_info.append(f"Platform: {platform}")
    if device_type:
        device_info.append(f"Device: {device_type}")
    if os_info:
        device_info.append(f"OS: {os_info}")
    if browser_lang:
        device_info.append(f"Browser Lang: {browser_lang}")
    
    if device_info:
        print("Device Info: " + " | ".join(device_info))
    
    # Feedback
    feedback = record.get('feedback')
    if feedback is not None:
        print(f"Feedback: {feedback}")

def get_recent_records(hours_back: int = 1, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve recent records from chat_message_log collection."""
    try:
        print(f"🔍 Searching for records from the last {hours_back} hour(s)...")
        
        # Get all records
        all_records = vector_db.get_chat_history(session_id=None)
        
        if not all_records:
            print("No records found in chat_message_log collection.")
            return []
        
        print(f"📊 Total records in database: {len(all_records)}")
        
        # Filter for recent records
        recent_records = []
        for record in all_records:
            timestamp = record.get('timestamp')
            if timestamp and is_recent_timestamp(timestamp, hours_back):
                recent_records.append(record)
        
        print(f"📈 Found {len(recent_records)} recent records")
        
        # Sort by timestamp in descending order (most recent first)
        recent_records.sort(key=lambda x: parse_timestamp(x.get('timestamp', 0)) or 0, reverse=True)
        
        # Return the most recent records up to limit
        return recent_records[:limit]
        
    except Exception as e:
        print(f"❌ Error retrieving records: {e}")
        import traceback
        traceback.print_exc()
        return []

def generate_timeline_analysis(records: List[Dict[str, Any]]) -> None:
    """Generate timeline analysis for recent records."""
    if not records:
        return
    
    print(f"\n{'='*70}")
    print("TIMELINE ANALYSIS")
    print(f"{'='*70}")
    
    # Group by time periods
    current_time = time.time()
    time_groups = {
        'Last 5 minutes': [],
        'Last 15 minutes': [],
        'Last 30 minutes': [],
        'Last 60 minutes': [],
        'Older': []
    }
    
    for record in records:
        timestamp = parse_timestamp(record.get('timestamp'))
        if timestamp is None:
            continue
            
        time_diff_minutes = (current_time - timestamp) / 60
        
        if time_diff_minutes <= 5:
            time_groups['Last 5 minutes'].append(record)
        elif time_diff_minutes <= 15:
            time_groups['Last 15 minutes'].append(record)
        elif time_diff_minutes <= 30:
            time_groups['Last 30 minutes'].append(record)
        elif time_diff_minutes <= 60:
            time_groups['Last 60 minutes'].append(record)
        else:
            time_groups['Older'].append(record)
    
    for period, period_records in time_groups.items():
        if period_records:
            print(f"\n{period}: {len(period_records)} messages")
            
            # Show message types in this period
            msg_types = [r.get('message_type') for r in period_records if r.get('message_type')]
            if msg_types:
                type_counts = {}
                for msg_type in msg_types:
                    type_counts[msg_type] = type_counts.get(msg_type, 0) + 1
                
                print("  Message types:", ", ".join([f"{k}: {v}" for k, v in type_counts.items()]))
            
            # Show languages in this period
            languages = [r.get('detected_language') for r in period_records if r.get('detected_language')]
            if languages:
                lang_counts = {}
                for lang in languages:
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
                
                print("  Languages:", ", ".join([f"{k}: {v}" for k, v in lang_counts.items()]))

def generate_recent_statistics(records: List[Dict[str, Any]]) -> None:
    """Generate statistics specifically for recent records."""
    if not records:
        print("\n❌ No recent records to analyze.")
        return
    
    print(f"\n{'='*70}")
    print("RECENT ACTIVITY STATISTICS")
    print(f"{'='*70}")
    
    total_records = len(records)
    print(f"Total Recent Records: {total_records}")
    
    if total_records == 0:
        return
    
    # Time range
    timestamps = [parse_timestamp(r.get('timestamp')) for r in records if r.get('timestamp')]
    if timestamps:
        oldest = min(timestamps)
        newest = max(timestamps)
        time_span = (newest - oldest) / 60  # minutes
        
        print(f"Time Span: {time_span:.1f} minutes")
        print(f"Oldest Record: {format_timestamp_human(oldest)}")
        print(f"Newest Record: {format_timestamp_human(newest)}")
    
    # Language distribution
    languages = [r.get('detected_language') for r in records if r.get('detected_language')]
    if languages:
        lang_counts = {}
        for lang in languages:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
        
        print(f"\nLanguage Distribution (detected_language):")
        for lang, count in sorted(lang_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(languages)) * 100
            print(f"  {lang}: {count} ({percentage:.1f}%)")
    
    # Message type distribution
    message_types = [r.get('message_type') for r in records if r.get('message_type')]
    if message_types:
        type_counts = {}
        for msg_type in message_types:
            type_counts[msg_type] = type_counts.get(msg_type, 0) + 1
        
        print(f"\nMessage Type Distribution:")
        for msg_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(message_types)) * 100
            print(f"  {msg_type}: {count} ({percentage:.1f}%)")
    
    # Assistant distribution
    assistants = [r.get('assist_name') for r in records if r.get('assist_name')]
    if assistants:
        assist_counts = {}
        for assist in assistants:
            assist_counts[assist] = assist_counts.get(assist, 0) + 1
        
        print(f"\nAssistant Distribution:")
        for assist, count in sorted(assist_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(assistants)) * 100
            print(f"  {assist}: {count} ({percentage:.1f}%)")
    
    # Response time statistics
    response_times = [r.get('response_time') for r in records if r.get('response_time')]
    if response_times:
        avg_response_time = sum(response_times) / len(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        
        print(f"\nResponse Time Statistics:")
        print(f"  Average: {avg_response_time:.2f}s")
        print(f"  Minimum: {min_response_time:.2f}s")
        print(f"  Maximum: {max_response_time:.2f}s")
        print(f"  Total samples: {len(response_times)}")
    
    # Session analysis
    sessions = [r.get('session_id') for r in records if r.get('session_id')]
    if sessions:
        unique_sessions = set(sessions)
        print(f"\nSession Analysis:")
        print(f"  Total Sessions: {len(unique_sessions)}")
        print(f"  Messages per session (avg): {len(records) / len(unique_sessions):.1f}")
    
    # Error detection
    error_indicators = []
    for record in records:
        content = record.get('content', '').lower()
        if any(error_word in content for error_word in ['error', 'failed', 'exception', 'timeout']):
            error_indicators.append(record.get('message_id'))
    
    if error_indicators:
        print(f"\n⚠️  Potential Issues Found: {len(error_indicators)} messages contain error keywords")

def main():
    """Main function with command-line argument parsing."""
    parser = argparse.ArgumentParser(description="Analyze recent chat message logs from vector database.")
    parser.add_argument("-n", "--number", type=int, default=10, help="Number of recent records to display (default: 10)")
    parser.add_argument("--hours", "--hours-back", type=float, default=1, help="Hours back to look (default: 1 hour)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show detailed information")
    parser.add_argument("--no-timeline", action="store_true", help="Skip timeline analysis")
    parser.add_argument("--raw-time", action="store_true", help="Show raw timestamps instead of relative time")
    
    args = parser.parse_args()
    
    print("🔍 Recent Chat Message Log Analysis Tool")
    print("=" * 80)
    print(f"Looking for records from the last {args.hours} hour(s)")
    print(f"Maximum records to show: {args.number}")
    print("=" * 80)
    
    try:
        # Get recent records
        recent_records = get_recent_records(hours_back=args.hours, limit=args.number)
        
        if not recent_records:
            print("\n❌ No recent records found in the specified time range.")
            print("💡 This could mean:")
            print("   - No activity in the specified time period")
            print("   - Timestamp format issues in the database")
            print("   - Database connection problems")
            return
        
        print(f"\n📊 Found {len(recent_records)} recent records:")
        
        # Display each record
        for i, record in enumerate(recent_records):
            display_message_record(record, i, show_relative_time=not args.raw_time)
        
        # Generate timeline analysis
        if not args.no_timeline:
            generate_timeline_analysis(recent_records)
        
        # Generate statistics
        generate_recent_statistics(recent_records)
        
        print(f"\n✅ Analysis complete!")
        print(f"📈 Analyzed {len(recent_records)} recent records from the last {args.hours} hour(s)")
        
    except Exception as e:
        print(f"\n❌ Error in main function: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()