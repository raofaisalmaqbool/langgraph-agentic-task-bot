"""Date/time parsing utilities."""
import dateparser
from datetime import datetime
from typing import Optional
import pytz


def parse_datetime(date_string: str, timezone: str = "UTC") -> Optional[str]:
    """
    Parse natural language date/time string into ISO format.
    
    Args:
        date_string: Natural language date/time (e.g., "next Monday at 3 PM")
        timezone: Target timezone (default: UTC)
    
    Returns:
        ISO formatted datetime string or None if parsing fails
    """
    try:
        # Parse the date string
        parsed_date = dateparser.parse(
            date_string,
            settings={
                'PREFER_DATES_FROM': 'future',
                'TIMEZONE': timezone,
                'RETURN_AS_TIMEZONE_AWARE': True
            }
        )
        
        if parsed_date:
            # Convert to ISO format
            return parsed_date.isoformat()
        return None
    except Exception as e:
        print(f"Error parsing date '{date_string}': {e}")
        return None


def format_datetime(iso_datetime: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format ISO datetime string to readable format.
    
    Args:
        iso_datetime: ISO formatted datetime string
        format_str: Output format string
    
    Returns:
        Formatted datetime string
    """
    try:
        dt = datetime.fromisoformat(iso_datetime)
        return dt.strftime(format_str)
    except Exception as e:
        print(f"Error formatting datetime '{iso_datetime}': {e}")
        return iso_datetime
