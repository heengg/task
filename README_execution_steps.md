## Environment & Setup

The project uses **Python**, **pytest**, and **Playwright** for browser automation.

### Step-by-Step Installation:

1. **Open PowerShell** and navigate to your project directory:
   ```powershell
   cd "D:\New folder\QA\test"
   ```

2. **Create and activate a virtual environment** (highly recommended to avoid dependency conflicts):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install required Python packages**:
   ```powershell
   pip install pytest playwright pytest-playwright
   ```

4. **Install Playwright Browser Binaries** (Chromium):
   ```powershell
   playwright install chromium
   ```

---

## Configuration: Gmail App Password

This script uses a **Gmail `+` aliasing strategy** to generate unique emails per test run while delivering them to a single inbox. To allow the script to read your Gmail via IMAP, you **must** configure an App Password.

1. Log into your target Gmail account
2. Go to **Google Account** > **Security**.
3. Ensure **2-Step Verification** is turned **ON**.
4. go to  https://myaccount.google.com/apppasswords
5. Click **Create** (or `+ App password`), name it "QA Automation", and copy the generated **16-character password**.
6. Open `test_gm.py` and update the configuration block at the top:
   ```python
   QA_GMAIL_ADDRESS = "your_email@gmail.com"  
   QA_GMAIL_APP_PASSWORD = "your_16_char_password_without_spaces" 
   ``

---

## Test Data & Accounts

| Field | Test Data Used | Notes |
| :--- | :--- | :--- |
| **Email Address** | `m.aashish526+<timestamp>@gmail.com` | Uses Gmail `+` aliasing. Unique per run, delivers to main inbox. |
| **First Name** | `John1` | Dummy data |
| **Last Name** | `Doe` | Dummy data |
| **Phone Number** | `9825186228` | Dummy data |
| **Password** | `password@!12As` | Meets standard complexity requirements |
| **Agency Name** | `agency1` | Dummy data |
| **Role** | `admin` | Dummy data |
| **Country** | `France` | Selected via dropdown |
| **Experience** | `1 year` | Selected via dropdown |
| **Students Recruited**| `100` | Dummy data |
| **Focus Area** | `Admission` | Dummy data |
| **Success Metrics** | `90` | Dummy data |
| **Services** | Career Counseling, Admission Apps, Visa Processing, Test Prepration | Checkboxes selected |
| **Business Reg. No.** | `2` | Dummy data |
| **Preferred Countries**| Universities, Colleges | Selected via dropdown & checkboxes |
| **Certification** | `ICEF` | Dummy data |
| **File Uploads** | `logo.svg` | **Auto-generated** by the script if missing. No manual file needed. |

---

## Run the Tests

Ensure your virtual environment is activated (`.venv\Scripts\activate`).

### Run in Headed Mode (Visible Browser - Recommended for debugging)
```powershell
pytest signup_automation_script.py -v --headed
```

### Run in Headless Mode (Faster, for CI/CD or background execution)
```powershell
pytest signup_automation_script.py -v
```


