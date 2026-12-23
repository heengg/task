import re
import time
import imaplib
import email
from email.header import decode_header
import pytest
from playwright.sync_api import Page, expect


# QA_GMAIL_ADDRESS = "youreamil"
# QA_GMAIL_APP_PASSWORD = "yourpassword" 

def get_unique_email():
    username, domain = QA_GMAIL_ADDRESS.split('@')
    return f"{username}+{int(time.time())}@{domain}"


def get_verification_code_from_gmail(expected_email: str, max_attempts=6, delay=5):
    """Polls Gmail, strictly matching the unique email address of this exact run."""
    clean_password = QA_GMAIL_APP_PASSWORD.replace(" ", "")
    
    for attempt in range(1, max_attempts + 1):
        try:
            print(f"\n--- Attempt {attempt}: Connecting to Gmail IMAP... ---")
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(QA_GMAIL_ADDRESS, clean_password)
            mail.select("inbox")
            
            status, messages = mail.search(None, "ALL")
            if status != "OK" or not messages[0]:
                print("No emails found in inbox at all.")
                mail.close()
                mail.logout()
                time.sleep(delay)
                continue
            
            email_ids = messages[0].split()
            print(f"Found {len(email_ids)} total emails. Checking the 10 most recent...")
            
            recent_emails = email_ids[-10:] if len(email_ids) >= 10 else email_ids
            
            for email_id in reversed(recent_emails):
                res, msg_data = mail.fetch(email_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        to_header = msg.get("To", "")
                        subject = msg.get("Subject", "")
                        sender = msg.get("From", "")
                        
                        print(f"Checking: To='{to_header}' | From='{sender}' | Subject='{subject}'")
                        
                        if expected_email not in to_header:
                            print(f"Skipped: 'To' header does not contain {expected_email}")
                            continue
                        
                        print(f"MATCH FOUND! This email was sent to {expected_email}")
                        
                        body = ""
                        if msg.is_multipart():
                            for part in msg.walk():
                                if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition", "")):
                                    body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                                    break
                        else:
                            body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
                        
                        print(f"Body preview:\n{body[:300]}...\n")
                        
                        patterns = [r"\b(\d{6})\b"]
                        for pattern in patterns:
                            matches = re.findall(pattern, body)
                            if matches:
                                code = matches[0]
                                print(f"SUCCESS: Found valid 6-digit code '{code}'")
                                mail.close()
                                mail.logout()
                                return code
                        
                        print(f"Match found, but no 6-digit code in body. Continuing search...")
            
            print(f"Correct email not found in the last 10 emails. Waiting {delay}s...")
            mail.close()
            mail.logout()
            time.sleep(delay)
            
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(delay)
            
    raise Exception("Could not find verification code in Gmail after all attempts.")


def test_example(page: Page) -> None:
    email_address = get_unique_email()
    print(f"\n=== Registering with: {email_address} ===")

    page.goto("https://authorized-partner.vercel.app/")
    page.locator("button").filter(has_text=re.compile(r"^Join Us Now$")).click()
    page.get_by_role("checkbox", name="I agree to the Terms of").click()
    page.get_by_role("button", name="Continue").click()
    page.get_by_role("textbox", name="First Name").fill("John1")
    page.get_by_role("textbox", name="Last Name").fill("Doe")
    page.get_by_role("textbox", name="Email Address").fill(email_address)
    page.get_by_role("textbox", name="Phone Number").fill("9825186438")
    page.locator('input[name="password"]').fill("password@!12As")
    page.locator('input[name="confirmPassword"]').fill("password@!12As")
    page.get_by_role("button", name="Next").click()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(3000)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=3000)
    print("\n--- Starting Gmail verification polling ---")
    code = get_verification_code_from_gmail(email_address)
    print(f"\n VERIFICATION CODE : {code} ")
    
    # Robust OTP filling
    page.wait_for_timeout(1000)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=5000)
    otp_locator = page.locator('input[autocomplete="one-time-code"], input[name*="otp"], input[name*="code"], input[type="number"]').first
    if not otp_locator.is_visible():
        otp_locator = page.get_by_role("textbox").first
        
    otp_locator.click()
    otp_locator.fill(code)
    
    page.get_by_role("button", name="Verify Code").click()
    
    # Wait for Step 3 to load
    print("Waiting for Step 3 (Agency Details) to load...")
    page.wait_for_selector('input[name="Name"], [placeholder*="Name"], [aria-label*="Name"]', timeout=15000)
    page.wait_for_timeout(2000)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=2000)

    # === STEP 3: Agency Details ===
    page.get_by_role("textbox", name="Name").fill("agency1")
    page.get_by_role("textbox", name="Role in Agency").fill("admin")
    page.get_by_role("textbox", name="Email Address").fill(f"agency+{int(time.time())}@gmail.com")
    page.get_by_role("textbox", name="Website").fill("example.com")
    page.get_by_role("textbox", name="Address", exact=True).fill("Berlin")

    # Country selection: Wait for the actual text option instead of a generic listbox
    page.get_by_role("combobox").click()
    page.locator('div').filter(has_text=re.compile(r"^France$")).wait_for(state="visible", timeout=10000)
    page.locator('div').filter(has_text=re.compile(r"^France$")).click(force=True)
    page.wait_for_timeout(500)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=500)

    next_btn = page.get_by_role("button", name="Next")
    expect(next_btn).to_be_enabled(timeout=5000)
    next_btn.click()
    page.wait_for_url("**/register?step=professional-experience", timeout=10000)
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # === STEP 4: Professional Experience ===
    page.get_by_role("combobox").first.click()
    page.locator('div').filter(has_text=re.compile(r"^1 year$")).wait_for(state="visible", timeout=10000)
    page.locator('div').filter(has_text=re.compile(r"^1 year$")).click(force=True)
    page.wait_for_timeout(500)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=500)
    
    page.get_by_role("spinbutton", name="Number of Students Recruited").fill("100")
    page.get_by_role("textbox", name="Focus Area").fill("Admission")
    page.get_by_role("spinbutton", name="Success Metrics").fill("90")
    
    page.get_by_role("checkbox", name="Career Counseling").click()
    page.get_by_role("checkbox", name="Admission Applications").click()
    page.get_by_role("checkbox", name="Visa Processing").click()
    page.get_by_role("checkbox", name="Test Prepration").click()

    next_btn = page.get_by_role("button", name="Next")
    expect(next_btn).to_be_enabled(timeout=5000)
    next_btn.click()
    page.wait_for_url("**/register?step=verification", timeout=10000)
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # === STEP 5: Verification and Preferences ===
    page.get_by_role("textbox", name="Business Registration Number").fill("2")

    page.get_by_role("combobox", name="Preferred Countries").click()
    page.locator('div').filter(has_text=re.compile(r"^Universities$")).wait_for(state="visible", timeout=10000)
    page.locator('div').filter(has_text=re.compile(r"^Universities$")).click(force=True)
    page.locator('div').filter(has_text=re.compile(r"^Colleges$")).click(force=True)
    page.wait_for_timeout(500)
    # expect(page.get_by_role("button", name="Next")).to_be_enabled(timeout=500)
    
    page.get_by_role("checkbox", name="Universities").click()
    page.get_by_role("checkbox", name="Colleges").click()
    page.get_by_role("textbox", name="Certification Details (").fill("ICEF")

    page.get_by_text("Upload a file or drag and drop").first.click()
    page.get_by_role("button", name="Choose File").first.set_input_files("logo.svg")
    page.locator(".flex.flex-col.items-center").first.click()
    page.get_by_role("button", name="Choose File").nth(1).set_input_files("logo.svg")
    page.get_by_role("button", name="Add Documents").click()
    page.get_by_role("button", name="Choose File").nth(2).set_input_files("logo.svg")
    page.get_by_role("button", name="Submit").click()

    page.goto("https://authorized-partner.vercel.app/admin/profile")
    print("\nTEST COMPLETED SUCCESSFULLY!")