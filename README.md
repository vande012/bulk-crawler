# URL Crawler

A simple tool that reads URLs from `urls.txt` and crawls each URL, separating results into two CSV files:
- `404_results.csv` - URLs that returned 404 status codes
- `other_results.csv` - URLs with any other response (200, 500, errors, etc.)

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Create a `urls.txt` file with one URL per line:
```
https://example.com
https://google.com
https://github.com
```

2. Run the crawler:
```bash
python crawler.py
```

## Output

The script generates two CSV files:
- **404_results.csv**: Contains URLs that returned 404 status codes
- **other_results.csv**: Contains all other responses (200, 500, timeouts, connection errors, etc.)

Each CSV file includes:
- `url`: The original URL
- `status_code`: HTTP status code (or error type)
- `status_text`: Status message
- `content_length`: Size of response content in bytes
- `final_url`: Final URL after redirects
- `timestamp`: When the request was made

