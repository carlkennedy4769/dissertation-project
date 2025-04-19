import unittest
import requests
import json
import time
import math
import random
import string
from concurrent.futures import ThreadPoolExecutor

class TestKNNGeospatialSecurity(unittest.TestCase):
    """Security tests for KNN recommendation engine and geospatial functions"""
    
    BASE_URL = "http://localhost:5000"  # Update with your actual API base URL
    
    def setUp(self):
        """Setup common test data"""
        self.valid_payload = {
            "number_bedrooms": "3",
            "current_energy_rating": "C",
            "property_type": "House",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
    def test_sql_injection_in_knn_parameters(self):
        """Test for SQL injection vulnerabilities in KNN parameters"""
        # Potentially dangerous payloads
        injection_tests = [
            # Local authority injection attempts
            {"local_authority": "E08000012' OR 1=1; --"},
            {"local_authority": "E08000012; DROP TABLE properties; --"},
            {"local_authority": "E08000012' UNION SELECT username,password FROM users; --"},
            
            # University name injection attempts
            {"selectedUniversity": "University of Liverpool' OR 1=1; --"},
            {"selectedUniversity": "University of Liverpool'; UPDATE user_properties SET is_favourite=true; --"},
            
            # Numeric parameter injection attempts
            {"maxDistance": "5; DELETE FROM properties; --"},
            {"number_bedrooms": "3 OR 1=1"},
        ]
        
        for inject_param in injection_tests:
            # Create payload with injection attempt
            payload = self.valid_payload.copy()
            payload.update(inject_param)
            
            # Send request and analyze response
            response = requests.post(f"{self.BASE_URL}/api/property/knnSearch", json=payload)
            
            # If the API returns a 200 response, check that it doesn't reveal unexpected data
            if response.status_code == 200:
                try:
                    data = response.json()
                    # Verify expected structure
                    if isinstance(data, list):
                        # Check that only expected properties are returned
                        for prop in data:
                            self.assertIn("uprn", prop)  # Should always have an ID
                            
                            # Check for evidence of sql injection success (too many results)
                            if len(data) > 100:
                                self.fail(f"Possible SQL injection: returned {len(data)} results with payload {inject_param}")
                                
                            # Check for evidence of unexpected tables/data
                            for key in prop.keys():
                                self.assertNotIn("password", key.lower())
                                self.assertNotIn("username", key.lower())
                except json.JSONDecodeError:
                    # If response isn't valid JSON, likely not injectable but log it
                    print(f"Warning: Non-JSON response with payload {inject_param}")
                    
    def test_parameter_fuzzing(self):
        """Test robustness against unexpected input (fuzzing)"""
        fuzz_tests = [
            # Type confusion tests
            {"number_bedrooms": None},
            {"number_bedrooms": True},
            {"number_bedrooms": []},
            {"number_bedrooms": {}},
            {"number_bedrooms": ""},
            
            # Numeric range tests
            {"number_bedrooms": "9999999999"},
            {"maxDistance": "9999999"},
            {"number_bedrooms": "-1"},
            {"maxDistance": "-100"},
            
            # Weird characters
            {"property_type": "🏠"},
            {"property_type": "<script>alert('XSS')</script>"},
            {"current_energy_rating": "Z"},  # Invalid rating
            {"selectedUniversity": "DROP TABLE users;"},
            
            # Extremely long values
            {"selectedUniversity": "U" * 10000},
            {"local_authority": "X" * 10000},
            
            # Missing required fields
            {"selectedUniversity": None, "local_authority": None}
        ]
        
        for fuzz_param in fuzz_tests:
            payload = self.valid_payload.copy()
            payload.update(fuzz_param)
            
            try:
                # Send the request, but wrap in try/except to catch any API errors
                response = requests.post(
                    f"{self.BASE_URL}/api/property/knnSearch",
                    json=payload,
                    timeout=5  # Prevent hanging on problematic inputs
                )
                
                # We just check that the server doesn't crash and returns a valid response
                # A 400 Bad Request is acceptable for invalid input
                self.assertIn(response.status_code, [200, 400, 422])
                
            except requests.exceptions.RequestException as e:
                # API should never crash, even with malformed input
                self.fail(f"API crashed with fuzzing payload {fuzz_param}: {str(e)}")
                
    def test_knn_algorithm_numerical_attacks(self):
        """Test for numerical vulnerabilities in the KNN algorithm"""
        numerical_attacks = [
            # Extreme values that might cause overflow/underflow
            {"maxDistance": str(float('inf'))},
            {"maxDistance": str(float('nan'))},
            {"number_bedrooms": str(float('inf'))},
            {"number_bedrooms": str(1e308)},  # Close to max double
            
            # Division by zero attempts
            {"maxDistance": "0"},
            {"number_bedrooms": "0"},
        ]
        
        for attack in numerical_attacks:
            payload = self.valid_payload.copy()
            payload.update(attack)
            
            try:
                response = requests.post(f"{self.BASE_URL}/api/property/knnSearch", json=payload)
                # These inputs should be rejected with a 400 or still return 200 with empty/valid results
                self.assertIn(response.status_code, [200, 400])
                
                # If 200, the response should be a valid JSON
                if response.status_code == 200:
                    try:
                        json_response = response.json()
                        # Should be a list (empty or with valid property objects)
                        self.assertIsInstance(json_response, list)
                    except json.JSONDecodeError:
                        self.fail(f"Response not valid JSON with payload {attack}")
            except requests.exceptions.RequestException:
                self.fail(f"Request failed completely with payload {attack}")
                
    def test_geospatial_data_leakage(self):
        """Test for potential leakage of sensitive geospatial data"""
        # Test if precise coordinates are inadvertently exposed
        response = requests.post(f"{self.BASE_URL}/api/property/knnSearch", json=self.valid_payload)
        
        if response.status_code == 200:
            result = response.json()
            for property_obj in result:
                # Verify precise coordinates aren't leaked directly
                # For privacy reasons, coordinates should be obscured or absent
                self.assertNotIn('latitude', property_obj)
                self.assertNotIn('longitude', property_obj)
                self.assertNotIn('lat', property_obj)
                self.assertNotIn('lng', property_obj)
                self.assertNotIn('coordinates', property_obj)
                
                # Low precision values like 'liverpool_distance' are acceptable
                # But they shouldn't reveal precise locations
    
    def test_rate_limiting(self):
        """Test if the API implements rate limiting for expensive operations"""
        start_time = time.time()
        request_count = 20  # Number of requests to send rapidly
        concurrent_requests = 5  # Number of concurrent requests
        
        # Function to send a request and return the response time
        def send_request():
            # Add a small random parameter to prevent response caching
            payload = self.valid_payload.copy()
            random_str = ''.join(random.choice(string.ascii_letters) for _ in range(5))
            payload['random'] = random_str
            
            start = time.time()
            response = requests.post(f"{self.BASE_URL}/api/property/knnSearch", json=payload)
            duration = time.time() - start
            return response.status_code, duration
        
        # Send multiple requests concurrently
        with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
            results = list(executor.map(lambda _: send_request(), range(request_count)))
        
        # Count success/failure
        success_count = sum(1 for status, _ in results if status == 200)
        
        # Analyze if rate limiting is in place
        total_duration = time.time() - start_time
        
        # If ALL requests succeed very quickly, rate limiting might be missing
        if success_count == request_count and total_duration < 2:
            print(f"Warning: All {request_count} requests succeeded quickly ({total_duration:.2f}s). " 
                  f"Consider implementing rate limiting for KNN searches.")
        
        # If some requests failed with 429 Too Many Requests, rate limiting is working
        rate_limited = any(status == 429 for status, _ in results)
        if rate_limited:
            print("Rate limiting appears to be implemented properly.")
                
    def test_path_traversal_in_local_authority(self):
        """Test for path traversal vulnerabilities in local authority parameter"""
        traversal_attempts = [
            {"local_authority": "../../../etc/passwd"},
            {"local_authority": "..\\..\\..\\Windows\\System32\\config\\SAM"},
            {"local_authority": "/etc/shadow"},
            {"local_authority": "C:\\boot.ini"},
            {"local_authority": "file:///etc/passwd"},
        ]
        
        for attempt in traversal_attempts:
            payload = self.valid_payload.copy()
            payload.update(attempt)
            
            response = requests.post(f"{self.BASE_URL}/api/property/knnSearch", json=payload)
            
            # Should not return file contents (check response size and type)
            self.assertIn(response.status_code, [200, 400, 404])
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    
                    # If result is empty or a normal property list, that's good
                    if len(result) > 0:
                        self.assertIsInstance(result, list)
                        for item in result:
                            self.assertIn("uprn", item)  # Check it's actually a property
                    
                    # Check response isn't suspiciously large
                    self.assertLess(len(response.content), 1000000)  # Arbitrary size check
                    
                except json.JSONDecodeError:
                    # Response should be valid JSON
                    self.fail(f"Non-JSON response with payload {attempt}")


if __name__ == "__main__":
    unittest.main()