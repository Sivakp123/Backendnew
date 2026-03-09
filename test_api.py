"""
Test script for Diabetes Risk Prediction API
Run this after starting the server with: python app.py
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_single_prediction():
    """Test single patient prediction"""
    print("\n=== Testing Single Prediction ===")
    
    patient_data = {
        "Age": 45,
        "BMI": 28.5,
        "Smoke": 1,
        "Alcohol": 1,
        "FastFood": 2,
        "Stress": 2,
        "ElectronicDevices": 3,
        "Exercise": 1,
        "Sleep": 2,
        "Water": 1,
        "FamilyHistory": 1,
        "NormalBP": 0
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=patient_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_low_risk_prediction():
    """Test low risk patient"""
    print("\n=== Testing Low Risk Prediction ===")
    
    patient_data = {
        "Age": 25,
        "BMI": 22.0,
        "Smoke": 0,
        "Alcohol": 0,
        "FastFood": 0,
        "Stress": 1,
        "ElectronicDevices": 2,
        "Exercise": 3,
        "Sleep": 3,
        "Water": 3,
        "FamilyHistory": 0,
        "NormalBP": 1
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=patient_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200:
        print(f"[OK] Risk Level: {result['risk_analysis']['level']}")
        print(f"[OK] Horizon: {result['risk_analysis']['horizon']}")
    
    return response.status_code == 200


def test_high_risk_prediction():
    """Test high risk patient"""
    print("\n=== Testing High Risk Prediction ===")
    
    patient_data = {
        "Age": 65,
        "BMI": 38.0,
        "Smoke": 1,
        "Alcohol": 1,
        "FastFood": 3,
        "Stress": 3,
        "ElectronicDevices": 3,
        "Exercise": 0,
        "Sleep": 1,
        "Water": 0,
        "FamilyHistory": 1,
        "NormalBP": 0
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=patient_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200:
        print(f"[OK] Risk Level: {result['risk_analysis']['level']}")
        print(f"[OK] Horizon: {result['risk_analysis']['horizon']}")
    
    return response.status_code == 200


def test_batch_prediction():
    """Test batch prediction"""
    print("\n=== Testing Batch Prediction ===")
    
    patients = [
        {
            "Age": 30,
            "BMI": 24.0,
            "Smoke": 0,
            "Alcohol": 0,
            "FastFood": 1,
            "Stress": 1,
            "ElectronicDevices": 2,
            "Exercise": 2,
            "Sleep": 2,
            "Water": 2,
            "FamilyHistory": 0,
            "NormalBP": 1
        },
        {
            "Age": 55,
            "BMI": 32.0,
            "Smoke": 1,
            "Alcohol": 1,
            "FastFood": 2,
            "Stress": 2,
            "ElectronicDevices": 2,
            "Exercise": 1,
            "Sleep": 1,
            "Water": 1,
            "FamilyHistory": 1,
            "NormalBP": 0
        }
    ]
    
    response = requests.post(
        f"{BASE_URL}/predict/batch",
        json=patients,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_recommendations_endpoint():
    """Test standalone recommendations endpoint"""
    print("\n=== Testing Recommendations Endpoint ===")
    
    patient_data = {
        "Age": 45,
        "BMI": 28.5,
        "Smoke": 1,
        "Alcohol": 1,
        "FastFood": 2,
        "Stress": 2,
        "ElectronicDevices": 3,
        "Exercise": 1,
        "Sleep": 2,
        "Water": 1,
        "FamilyHistory": 1,
        "NormalBP": 0
    }
    
    response = requests.post(
        f"{BASE_URL}/recommendations",
        json=patient_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Priority: {result['priority']}")
    print(f"Lifestyle Corrections: {len(result['lifestyle_corrections'])} items")
    for correction in result['lifestyle_corrections'][:3]:
        print(f"  - {correction}")
    print(f"Health Tips: {list(result['health_tips'].keys())}")
    
    return response.status_code == 200


def main():
    print("=" * 50)
    print("Diabetes Risk Prediction API - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_check),
        ("Single Prediction", test_single_prediction),
        ("Low Risk", test_low_risk_prediction),
        ("High Risk", test_high_risk_prediction),
        ("Batch Prediction", test_batch_prediction),
        ("Recommendations", test_recommendations_endpoint),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except requests.exceptions.ConnectionError:
            print(f"\n[ERROR] Could not connect to server at {BASE_URL}")
            print("Make sure the API is running: python app.py")
            return
        except Exception as e:
            print(f"\n[ERROR] {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 50)


if __name__ == "__main__":
    main()
