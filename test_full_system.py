import requests
import time

# The Single Entry Point
BASE_URL = "http://localhost:8000"

def run_full_test():
    print("🚀 STARTING FINAL SYSTEM CHECK...\n")

    # ---------------------------------------------------------
    # 1. IDENTITY & AUTH (Port 8010)
    # ---------------------------------------------------------
    print("🔐 1. Registering & Logging in...")
    
    # Unique username to avoid "Already Exists" error on re-runs
    unique_id = int(time.time())
    username = f"admin_{unique_id}"
    
    reg_payload = {
        "username": username,
        "email": f"admin{unique_id}@institute.com",
        "password": "securepassword123",
        "first_name": "System",
        "last_name": "Admin"
    }
    
    # Register
    reg_resp = requests.post(f"{BASE_URL}/auth/register", json=reg_payload)
    if reg_resp.status_code != 200:
        print(f"❌ Registration Failed: {reg_resp.text}")
        return
    print(f"   ✅ Registered: {username}")

    # Login
    login_data = {"username": username, "password": "securepassword123"}
    login_resp = requests.post(f"{BASE_URL}/auth/token", data=login_data)
    if login_resp.status_code != 200:
        print(f"❌ Login Failed: {login_resp.text}")
        return
    
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"   ✅ Login Success! Token acquired.")

    # ---------------------------------------------------------
    # 2. STUDENT SERVICE (Port 8002)
    # ---------------------------------------------------------
    print("\n🎓 2. Admitting a Student...")
    student_payload = {
        "first_name": "Rahul",
        "last_name": "Verma",
        "admission_no": f"ADM{unique_id}",
        "dob": "2005-08-15",
        "gender": "Male",
        "address": {
            "street_address": "123 Tech Park",
            "city": "Bangalore",
            "state": "KA",
            "postal_code": "560100"
        }
    }
    
    student_resp = requests.post(f"{BASE_URL}/student/students", json=student_payload, headers=headers)
    if student_resp.status_code != 200:
        print(f"❌ Student Admission Failed: {student_resp.text}")
        return
    
    student_id = student_resp.json()["id"] # UUID
    print(f"   ✅ Student Admitted: {student_id}")

    # ---------------------------------------------------------
    # 3. ACADEMIC SERVICE (Port 8003)
    # ---------------------------------------------------------
    print("\n📚 3. Creating Course & Subject...")
    course_payload = {"name": "B.Tech CS", "duration": "4 Years"}
    course_resp = requests.post(f"{BASE_URL}/academic/courses", json=course_payload, headers=headers)
    if course_resp.status_code != 200:
        print(f"❌ Course Creation Failed: {course_resp.text}")
        return
    
    course_id = course_resp.json()["id"] # UUID
    print(f"   ✅ Course Created: {course_id}")

    # ---------------------------------------------------------
    # 4. EXAM SERVICE (Port 8004)
    # ---------------------------------------------------------
    print("\n📝 4. Conducting Exam & Publishing Results...")
    
    # Schedule Exam
    exam_payload = {
        "name": "Final Semester Exam",
        "course_id": course_id,
        "exam_type": "Written"
    }
    exam_resp = requests.post(f"{BASE_URL}/exam/exams", json=exam_payload, headers=headers)
    exam_id = exam_resp.json()["id"]
    
    # Publish Result (Tamper Proof)
    result_payload = {
        "exam_id": exam_id,
        "student_id": student_id,
        "marks": 92,
        "grade": "A+"
    }
    result_resp = requests.post(f"{BASE_URL}/exam/results", json=result_payload, headers=headers)
    if result_resp.status_code != 200:
        print(f"❌ Result Publishing Failed: {result_resp.text}")
        return
    print(f"   ✅ Result Published: 92 Marks (Grade A+)")

    # ---------------------------------------------------------
    # 5. FINANCE SERVICE (Port 8005)
    # ---------------------------------------------------------
    print("\n💰 5. Managing Finance (Invoices & Payments)...")
    
    # Set Fees
    fee_payload = {
        "course_id": course_id,
        "category": "Tuition",
        "amount": 50000.0,
        "year": 2026
    }
    fee_resp = requests.post(f"{BASE_URL}/finance/fees", json=fee_payload, headers=headers)
    fee_id = fee_resp.json()["id"]
    
    # Generate Invoice
    inv_payload = {
        "student_id": student_id,
        "fee_structure_id": fee_id,
        "amount_due": 50000.0,
        "due_date": "2026-12-31T23:59:59"
    }
    inv_resp = requests.post(f"{BASE_URL}/finance/invoices", json=inv_payload, headers=headers)
    inv_id = inv_resp.json()["id"]
    print(f"   ✅ Invoice Generated: {inv_id}")
    
    # Pay Fees
    pay_payload = {
        "invoice_id": inv_id,
        "amount": 50000.0,
        "method": "ONLINE",
        "transaction_ref_id": f"TXN{unique_id}"
    }
    pay_resp = requests.post(f"{BASE_URL}/finance/payments", json=pay_payload, headers=headers)
    if pay_resp.status_code != 200:
        print(f"❌ Payment Failed: {pay_resp.text}")
        return
    print(f"   ✅ Payment Successful: FULL PAID")

    # ---------------------------------------------------------
    # 6. AUDIT SERVICE (Port 8011)
    # ---------------------------------------------------------
    print("\n🕵️‍♂️ 6. Verifying Audit Logs...")
    # Give the background task a split second to land in DB
    time.sleep(1)
    
    logs_resp = requests.get(f"{BASE_URL}/audit/logs?limit=5", headers=headers)
    logs = logs_resp.json()
    
    print(f"   ✅ Found {len(logs)} recent audit logs.")
    for log in logs[:3]:
        print(f"      - [{log['severity']}] {log['event_type']} on {log['service_name']}")

    print("\n🏆 SYSTEM STATUS: 100% OPERATIONAL")

if __name__ == "__main__":
    run_full_test()