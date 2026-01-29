import requests

# Gateway URL (Port 8000)
BASE_URL = "http://localhost:8000"

def test_system():
    print("Testing API Gateway on Port 8000...\n")

    # 1. Login (POST)
    print("1. Attempting Login via Gateway...")
    login_url = f"{BASE_URL}/auth/login"
    login_data = {"username": "MYBOSS", "password": "nandini@2004"}
    
    try:
        # Note: We use 'data=' for Form Data (OAuth2 standard)
        auth_response = requests.post(login_url, data=login_data)
        
        if auth_response.status_code == 200:
            token = auth_response.json()["access_token"]
            print(f"✅ Login Success! Token: {token[:15]}...")
        else:
            print(f"❌ Login Failed: {auth_response.text}")
            return
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return

    # 2. Access Protected Resource (POST)
    print("\n2. Creating a Course via Gateway...")
    course_url = f"{BASE_URL}/academic/courses"
    headers = {"Authorization": f"Bearer {token}"}
    course_data = {
        "name": "B.Sc Mathematics",
        "duration": "3 Years",
        "institute_id": 1
    }

    course_response = requests.post(course_url, json=course_data, headers=headers)
    
    if course_response.status_code == 200:
        print(f"✅ Course Created: {course_response.json()['name']}")
    else:
        print(f"❌ Course Creation Failed: {course_response.text}")

if __name__ == "__main__":
    test_system()