#!/usr/bin/env python3
"""
Simple URL crawler that reads URLs from urls.txt and separates results
into two CSV files: one for 404s and one for other responses.
"""

import csv
import requests
import sys
from urllib.parse import urlparse
from datetime import datetime

# Common browser user agent to avoid blocking
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def read_urls(filename):
    """Read URLs from a text file, one per line."""
    urls = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                url = line.strip()
                if url:  # Skip empty lines
                    urls.append(url)
    except FileNotFoundError:
        print(f"Error: {filename} not found!")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        sys.exit(1)
    
    return urls

def crawl_url(url, session, timeout=5):
    """Crawl a single URL and return status information."""
    try:
        # Use stream=True and limit content to avoid downloading large files
        response = session.get(url, timeout=timeout, 
                              allow_redirects=True, stream=True)
        # Only read first 1MB to get status and avoid large downloads
        content_length = 0
        try:
            for chunk in response.iter_content(chunk_size=1024*1024):  # 1MB chunks
                content_length += len(chunk)
                if content_length > 1024*1024:  # Stop after 1MB
                    break
        finally:
            response.close()  # Close connection immediately to free resources
        
        return {
            'url': url,
            'status_code': response.status_code,
            'status_text': response.reason,
            'content_length': content_length,
            'final_url': response.url,
            'timestamp': datetime.now().isoformat()
        }
    except requests.exceptions.Timeout:
        return {
            'url': url,
            'status_code': 'TIMEOUT',
            'status_text': 'Request timeout',
            'content_length': 0,
            'final_url': url,
            'timestamp': datetime.now().isoformat()
        }
    except requests.exceptions.ConnectionError:
        return {
            'url': url,
            'status_code': 'CONNECTION_ERROR',
            'status_text': 'Connection error',
            'content_length': 0,
            'final_url': url,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {
            'url': url,
            'status_code': 'ERROR',
            'status_text': str(e),
            'content_length': 0,
            'final_url': url,
            'timestamp': datetime.now().isoformat()
        }

def write_csv(filename, results, fieldnames):
    """Write results to a CSV file."""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

def main():
    input_file = 'urls.txt'
    output_404 = '404_results.csv'
    output_other = 'other_results.csv'
    
    print(f"Reading URLs from {input_file}...")
    urls = read_urls(input_file)
    
    if not urls:
        print("No URLs found in urls.txt!")
        sys.exit(1)
    
    print(f"Found {len(urls)} URLs to crawl.")
    print("Starting crawl...\n")
    
    # Create a session for connection pooling (faster)
    session = requests.Session()
    session.headers.update({'User-Agent': USER_AGENT})
    
    results_404 = []
    results_other = []
    
    fieldnames = ['url', 'status_code', 'status_text', 'content_length', 'final_url', 'timestamp']
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Crawling: {url}")
        result = crawl_url(url, session)
        
        if result['status_code'] == 404:
            results_404.append(result)
            print(f"  -> 404 Not Found")
        else:
            results_other.append(result)
            print(f"  -> Status: {result['status_code']}")
    
    session.close()
    
    # Write results to CSV files
    print(f"\nWriting {len(results_404)} 404 results to {output_404}...")
    write_csv(output_404, results_404, fieldnames)
    
    print(f"Writing {len(results_other)} other results to {output_other}...")
    write_csv(output_other, results_other, fieldnames)
    
    print("\nDone!")
    print(f"Summary:")
    print(f"  - 404s: {len(results_404)}")
    print(f"  - Other responses: {len(results_other)}")
    print(f"  - Total: {len(urls)}")

if __name__ == '__main__':
    main()

