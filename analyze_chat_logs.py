#!/usr/bin/env python3
"""
Advanced chat log analysis tool for post-analysis of chat messages.
Provides filtering, sorting, and detailed analysis capabilities.
"""

import os
import sys
import django
from datetime import datetime
from typing import List, Dict, Any, Optional
import argparse

# Add the project directory to the sys.path
sys.path.insert(0, '/Users/amolc/2025/ivybears-chatbot')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.vector_service import vector_db

def format_timestamp(timestamp: Any) -> str:
    """Convert timestamp to readable format."""
    try:
        if isinstance(timestamp, (int, float)):
            return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        elif isinstance(timestamp, str):
            # Try to parse ISO format string
            try:
                return datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M:%S')
            except:
                return timestamp
        else:
            return str(timestamp)
    except:
        return str(timestamp)

def display_message_record(record: Dict[str, Any], index: int, verbose: bool = False) -> None:
    """Display a single message record in a formatted way."""
    print(f"\n{'='*60}")
    print(f"RECORD #{index + 1}")
    print(f"{'='*60}")
    
    # Basic message info
    print(f"Message ID: {record.get('message_id', 'N/A')}")
    print(f"Session ID: {record.get('session_id', 'N/A')[:20]}...")  # Truncate long session IDs
    print(f"Message Type: {record.get('message_type', 'N/A')}")
    print(f"Assistant: {record.get('assist_name', 'N/A')}")
    
    # Language information
    print(f"Language: {record.get('lang', 'N/A')}")
    print(f"Detected Language: {record.get('detected_language', 'N/A')}")
    
    # Content (truncated for readability)
    content = record.get('content', 'N/A')
    if len(content) > 150:
        print(f"Content: {content[:150]}...")
    else:
        print(f"Content: {content}")
    
    # Query (if available)
    query = record.get('query')
    if query:
        if len(query) > 150:
            print(f"Query: {query[:150]}...")
        else:
            print(f"Query: {query}")
    
    # Timestamps
    timestamp = record.get('timestamp')
    if timestamp:
        print(f"Timestamp: {format_timestamp(timestamp)}")
    
    # Performance metrics
    response_time = record.get('response_time')
    if response_time:
        print(f"Response Time: {response_time:.2f}s")
    
    # Browser/Device info (always show key info, more detailed in verbose mode)
    platform = record.get('platform')
    device_type = record.get('device_type')
    os_info = record.get('os_info')
    browser_lang = record.get('browser_lang')
    user_agent = record.get('user_agent')
    
    browser_info = []
    if platform:
        browser_info.append(f"Platform: {platform}")
    if device_type:
        browser_info.append(f"Device: {device_type}")
    if os_info:
        browser_info.append(f"OS: {os_info}")
    if browser_lang:
        browser_info.append(f"Browser Lang: {browser_lang}")
    
    if browser_info:
        print("Browser/Device Info: " + " | ".join(browser_info))
    
    if verbose and user_agent:
        print(f"User Agent: {user_agent}")
    
    # User context (verbose mode)
    if verbose:
        ip_address = record.get('ip_address')
        if ip_address:
            print(f"IP Address: {ip_address}")
            
        country = record.get('country')
        if country:
            print(f"Country: {country}")
        
        timezone = record.get('timezone')
        if timezone:
            print(f"Timezone: {timezone}")
        
        screen_resolution = record.get('screen_resolution')
        if screen_resolution:
            print(f"Screen Resolution: {screen_resolution}")
        
        # Feedback
        feedback = record.get('feedback')
        if feedback is not None:
            print(f"Feedback: {feedback}")

def get_filtered_records(
    session_id: Optional[str] = None,
    message_type: Optional[str] = None,
    detected_language: Optional[str] = None,
    assistant: Optional[str] = None,
    limit: int = 100,
    sort_by: str = "timestamp",
    sort_order: str = "desc"
) -> List[Dict[str, Any]]:
    """Retrieve filtered and sorted records from chat_message_log collection."""
    try:
        # Get records using appropriate method
        if session_id:
            records = vector_db.get_chat_history(session_id=session_id)
        else:
            records = vector_db.get_chat_history(session_id=None)
        
        if not records:
            print("No records found in chat_message_log collection.")
            return []
        
        print(f"📊 Total records retrieved: {len(records)}")
        
        # Apply filters
        filtered_records = records
        
        if message_type:
            filtered_records = [r for r in filtered_records if r.get('message_type') == message_type]
            print(f"📋 After message_type filter: {len(filtered_records)}")
        
        if detected_language:
            filtered_records = [r for r in filtered_records if r.get('detected_language') == detected_language]
            print(f"📋 After detected_language filter: {len(filtered_records)}")
        
        if assistant:
            filtered_records = [r for r in filtered_records if r.get('assist_name') == assistant]
            print(f"📋 After assistant filter: {len(filtered_records)}")
        
        # Sort records by timestamp (newest first by default)
        reverse = sort_order.lower() == "desc"
        print(f"📊 Sorting by {sort_by} in {'descending' if reverse else 'ascending'} order")
        
        def sort_key(record):
            value = record.get(sort_by, '')
            # Handle timestamp sorting properly
            if sort_by == 'timestamp' and value:
                try:
                    # Convert ISO timestamp to timestamp for proper sorting
                    if isinstance(value, str):
                        return datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp()
                    return float(value)
                except:
                    return value
            return value
        
        try:
            filtered_records.sort(key=sort_key, reverse=reverse)
        except Exception as e:
            print(f"⚠️  Sorting failed: {e}, falling back to timestamp")
            # Fallback to timestamp if specified sort field doesn't work
            filtered_records.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        # Apply limit
        result = filtered_records[:limit]
        print(f"📊 Final result count: {len(result)}")
        return result
        
    except Exception as e:
        print(f"Error retrieving records: {e}")
        import traceback
        traceback.print_exc()
        return []

def generate_statistics(records: List[Dict[str, Any]]) -> None:
    """Generate and display statistics for the given records."""
    if not records:
        print("\n❌ No records to analyze.")
        return
    
    print(f"\n{'='*60}")
    print("COMPREHENSIVE STATISTICS")
    print(f"{'='*60}")
    
    total_records = len(records)
    print(f"Total Records Analyzed: {total_records}")
    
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
    
    # Country distribution
    countries = [r.get('country') for r in records if r.get('country')]
    if countries:
        country_counts = {}
        for country in countries:
            country_counts[country] = country_counts.get(country, 0) + 1
        
        print(f"\nTop Countries:")
        for country, count in sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            percentage = (count / len(countries)) * 100
            print(f"  {country}: {count} ({percentage:.1f}%)")
    
    # Platform distribution
    platforms = [r.get('platform') for r in records if r.get('platform')]
    if platforms:
        platform_counts = {}
        for platform in platforms:
            platform_counts[platform] = platform_counts.get(platform, 0) + 1
        
        print(f"\nPlatform Distribution:")
        for platform, count in sorted(platform_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(platforms)) * 100
            print(f"  {platform}: {count} ({percentage:.1f}%)")

def main():
    """Main function with command-line argument parsing."""
    parser = argparse.ArgumentParser(description="Analyze chat message logs from vector database.")
    parser.add_argument("-n", "--number", type=int, default=3, help="Number of records to display (default: 3)")
    parser.add_argument("-s", "--session", type=str, help="Filter by session ID")
    parser.add_argument("-t", "--type", type=str, choices=["user", "bot"], help="Filter by message type")
    parser.add_argument("-l", "--language", type=str, help="Filter by detected language")
    parser.add_argument("-a", "--assistant", type=str, help="Filter by assistant name")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show detailed information")
    parser.add_argument("--stats", action="store_true", help="Show comprehensive statistics")
    parser.add_argument("--sort-by", type=str, default="timestamp", help="Sort by field (default: timestamp)")
    parser.add_argument("--sort-order", type=str, choices=["asc", "desc"], default="desc", help="Sort order (default: desc)")
    
    args = parser.parse_args()
    
    print("🔍 Chat Message Log Analysis Tool")
    print("=" * 70)
    
    try:
        # Get filtered records
        records = get_filtered_records(
            session_id=args.session,
            message_type=args.type,
            detected_language=args.language,
            assistant=args.assistant,
            limit=args.number,
            sort_by=args.sort_by,
            sort_order=args.sort_order
        )
        
        if not records:
            print("\n❌ No records found matching the criteria.")
            return
        
        print(f"\n📊 Found {len(records)} records:")
        
        # Display each record
        for i, record in enumerate(records):
            display_message_record(record, i, args.verbose)
        
        # Show statistics if requested
        if args.stats:
            generate_statistics(records)
        else:
            # Quick summary
            print(f"\n{'='*60}")
            print("QUICK SUMMARY")
            print(f"{'='*60}")
            print(f"Total Records Shown: {len(records)}")
            
            # Language summary
            languages = [r.get('detected_language') for r in records if r.get('detected_language')]
            if languages:
                unique_langs = set(languages)
                print(f"Languages Found: {', '.join(sorted(unique_langs))}")
            
            # Message type summary
            message_types = [r.get('message_type') for r in records if r.get('message_type')]
            if message_types:
                unique_types = set(message_types)
                print(f"Message Types: {', '.join(sorted(unique_types))}")
            
            # Response time summary
            response_times = [r.get('response_time') for r in records if r.get('response_time')]
            if response_times:
                avg_time = sum(response_times) / len(response_times)
                print(f"Average Response Time: {avg_time:.2f}s")
        
        print(f"\n✅ Analysis complete!")
        
    except Exception as e:
        print(f"\n❌ Error in main function: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()