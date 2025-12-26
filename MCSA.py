import os
import sys
import time
import smtplib
from datetime import datetime
from dotenv import load_dotenv
from selenium import webdriver
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Configuration
STORE_ID = '185'  # Store ID (185 = Miami, 131 = Dallas)
PRODUCT_URL = "https://www.microcenter.com/product/690450/NVIDIA_GeForce_RTX_5090_Windforce_Overclocked_Triple_Fan_32GB_GDDR7_PCIe_50_Graphics_Card"
CHECK_INTERVAL = 60  # Seconds between stock checks


def get_timestamp():
    """Return current timestamp string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def wait_for_cloudflare(driver, timeout=60):
    """Wait for Cloudflare challenge to complete, return True if passed"""
    start = time.time()
    while time.time() - start < timeout:
        page_source = driver.page_source
        if "Just a moment" not in page_source and "Verifying you are human" not in page_source:
            elapsed = int(time.time() - start)
            if elapsed > 0:
                print(f"  Cloudflare passed after {elapsed}s")
            return True
        print(f"  [{get_timestamp()}] Waiting for Cloudflare... ({int(time.time() - start)}s)")
        time.sleep(3)
    print(f"  [{get_timestamp()}] Cloudflare timeout after {timeout}s")
    return False


def set_store_cookie(driver):
    """Load Microcenter and set store cookie, return True if successful"""
    print(f"[{get_timestamp()}] Loading microcenter.com...")
    driver.get("https://www.microcenter.com")

    if not wait_for_cloudflare(driver):
        return False

    # Set the store cookie
    driver.add_cookie({
        'name': 'storeSelected',
        'value': STORE_ID,
        'domain': '.microcenter.com',
        'path': '/',
        'secure': True,
        'httpOnly': False
    })

    print(f"[{get_timestamp()}] Loading product page...")
    driver.get(PRODUCT_URL)

    if not wait_for_cloudflare(driver):
        return False

    return True


def prompt():
    """Prompt user for email credentials"""
    print("Security Disclaimer:\n"
          "Your personal information can only be accessed by a system administrator while the program is running.\n"
          "This information cannot be accessed by outside users and is immediately deleted upon the end of program runtime.\n"
          "This means that you will have to re-enter your information every time the program is ran.\n"
          "\n"
          "Email Information Instructions:\n"
          "Go to myaccount.google.com, search 'App Passwords', and click the respective option.\n"
          "In the 'App name' field enter any title specific to this program.\n"
          "Copy and paste the newly generated password into the appropriate field below:")

    os.environ["email"] = input("Enter your email: ")
    os.environ["password"] = input("Enter your password: ")


def send_email(subject, body):
    """Send email notification"""
    try:
        email_user = os.getenv("email")
        email_password = os.getenv("password")

        if not email_user or not email_password:
            raise Exception("Email credentials not found")

        msg = MIMEMultipart()
        msg['From'] = email_user
        msg['To'] = email_user
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(email_user, email_password)
            server.sendmail(email_user, email_user, msg.as_string())

        print(f"[{get_timestamp()}] Email sent successfully!")
        return True

    except Exception as e:
        print(f"[{get_timestamp()}] Failed to send email: {e}")
        return False


def test_email():
    """Send test email to verify credentials"""
    print(f"[{get_timestamp()}] Sending test email...")
    success = send_email(
        'StockSmart - Test Email Successful',
        'This is a test email to confirm that your email login is correctly working.\n\n'
        'You may now let the application run in the background while it actively checks stock.'
    )
    if not success:
        print("Application will continue without email notifications")


def check_stock(driver):
    """Check stock status and send notification if in stock. Returns True if page loaded successfully."""
    if not set_store_cookie(driver):
        print(f"[{get_timestamp()}] Failed to load page (Cloudflare block)")
        return False

    page_source = driver.page_source

    if "'inStock':'True'" in page_source:
        print(f"[{get_timestamp()}] ✓ IN STOCK!")
        send_email(
            'StockSmart - Your Product is IN STOCK!',
            f'Your product is in stock at Microcenter!\n\n'
            f'Reserve it online or head to the store to get it while supplies last.\n\n'
            f'Click here to view/reserve:\n{PRODUCT_URL}\n\n'
            f'Store ID: {STORE_ID}'
        )
        return "IN_STOCK"
    else:
        print(f"[{get_timestamp()}] ✗ Out of Stock")
        return True


def create_driver():
    """Create and configure Chrome WebDriver with stealth options"""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--disable-logging")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-software-rasterizer")
    
    # Stealth options to bypass bot detection
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    service = Service(ChromeDriverManager().install())
    service.creation_flags = 0x08000000  # CREATE_NO_WINDOW flag on Windows
    
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(60)
    
    # Remove webdriver flag to appear more like a real browser
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    
    return driver


def main():
    # Setup
    prompt()
    load_dotenv(".venv/config.env")
    test_email()

    print(f"\n[{get_timestamp()}] Starting stock checker...")
    print(f"[{get_timestamp()}] Checking every {CHECK_INTERVAL} seconds")
    print(f"[{get_timestamp()}] Store ID: {STORE_ID}")
    print("-" * 50)

    try:
        while True:
            driver = None
            try:
                driver = create_driver()
                result = check_stock(driver)
                
                if result == "IN_STOCK":
                    driver.quit()
                    print(f"\n[{get_timestamp()}] Stock found! Exiting...")
                    sys.exit(0)
                    
            except KeyboardInterrupt:
                raise  # Re-raise to exit the outer try block
            except Exception as e:
                print(f"[{get_timestamp()}] ⚠ Error: {e}")
            finally:
                if driver:
                    try:
                        driver.quit()
                    except Exception:
                        pass

            print(f"[{get_timestamp()}] Next check in {CHECK_INTERVAL}s...")
            time.sleep(CHECK_INTERVAL)
            
    except KeyboardInterrupt:
        print(f"\n[{get_timestamp()}] Stopped by user (Ctrl+C)")
        sys.exit(0)


if __name__ == "__main__":
    main()
