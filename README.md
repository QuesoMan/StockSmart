# Micro Center Stock Application (MCSA) v2.0.0

###### *Licensed with Apache 2.0 - Check the **LICENSE** file in the main branch for more information*

Check the stock of a specific Micro Center product. Optionally, securely link your email to get notified when your selected product is in stock.

## What's New in v2.0.0

- **Cloudflare Bypass** - Automatic handling of Cloudflare bot protection
- **Stealth Mode** - Chrome stealth options to avoid detection
- **Better Logging** - Timestamps and status messages for all operations
- **Configuration at Top** - Easy-to-edit config variables (no more hunting for line numbers)
- **Graceful Exit** - Ctrl+C properly stops the program
- **Improved Email** - Notifications include direct product link

## Installation

**Note:** The default code monitors an NVIDIA RTX 5090 at Miami Micro Center

### Step-by-step instructions:

1. **Clone the repository:**
    ```bash
    git clone https://github.com/ayoTyler/Micro-Center-Stock-Application.git
    ```
    
2. **Install dependencies:**
    ```bash
    cd Micro-Center-Stock-Application
    pip install -r requirements.txt
    ```

3. **Configure the script** - Edit the top of `MCSA.py`:
    ```python
    # Configuration
    STORE_ID = '185'  # Your Micro Center store ID
    PRODUCT_URL = "https://www.microcenter.com/product/..."  # Product you want
    CHECK_INTERVAL = 60  # Seconds between checks
    ```

### Finding Your Store ID

1. Go to www.microcenter.com and select your store
2. Right-click the page → 'Inspect'
3. Click the >> arrows → select 'Application'
4. Under 'Storage' → 'Cookies'
5. Find `storeSelected` - that's your store ID

**Common Store IDs:**
| Store | ID |
|-------|-----|
| Dallas | 131 |
| Miami | 185 |
| Houston | 155 |

4. **Run the script:**
    ```bash
    python MCSA.py
    ```

5. **(Optional) Email Notifications:**
   
   Follow the prompts to link your Gmail for stock alerts:
   1. Go to myaccount.google.com
   2. Search 'App Passwords' and click it
   3. Create a new app password for this program
   4. Enter your email and the generated password when prompted

## Usage

```
[2025-12-26 02:30:00] Starting stock checker...
[2025-12-26 02:30:00] Checking every 60 seconds
[2025-12-26 02:30:00] Store ID: 185
--------------------------------------------------
[2025-12-26 02:30:01] Loading microcenter.com...
[2025-12-26 02:30:02] Loading product page...
[2025-12-26 02:30:03] ✗ Out of Stock
[2025-12-26 02:30:03] Next check in 60s...
```

Press `Ctrl+C` to stop the program.

## Troubleshooting

### Cloudflare Blocking
If you see "Waiting for Cloudflare..." messages timing out:
- Try using a VPN with a US server
- Cloudflare may be stricter for non-US connections

### Email Not Sending
- Make sure you're using an **App Password**, not your regular Gmail password
- Enable 2FA on your Google account if not already

## Future Update Plans

1. Show and email the amount in stock
2. GUI window
3. Multiple Micro Center stores - no code-changing required
4. Support for other websites

## Support

If this program helped you, buy me a coffee :)

https://buymeacoffee.com/ayotyler
