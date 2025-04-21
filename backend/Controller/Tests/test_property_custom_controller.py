import json
import unittest
from unittest.mock import patch
from flask import Flask
from Controller.propertyController import property_blueprint

class TestPropertyCustomController(unittest.TestCase):

    def setUp(self):
        """Set up a test Flask app with the property blueprint"""
        self.app = Flask(__name__)
        self.app.register_blueprint(property_blueprint)
        self.client = self.app.test_client()

    @patch("Service.propertyService.recommend_by_knn")
    def test_knn_search_endpoint_success(self, mock_recommend):
        """Test /api/property/knnSearch with valid parameters"""
        # Mock service response
        mock_recommend.return_value = [
            {
                "uprn": "1001",
                "address": "123 Test St",
                "property_type": "House",
                "current_energy_rating": "B"
            }
        ]
        
        # Test request
        payload = {
            "number_bedrooms": "2",
            "current_energy_rating": "B",
            "property_type": "House",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        response = self.client.post('/property/knnSearch',
                                  json=payload)
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['uprn'], "1001")
        
        # Updated to match actual implementation - passes full payload
        mock_recommend.assert_called_once_with(payload)

    def test_knn_search_missing_parameters(self):
        """Test /api/property/knnSearch with missing parameters"""
        response = self.client.post('/property/knnSearch',
                                  json={"number_bedrooms": "2"})
        
        
        self.assertEqual(response.status_code, 500)
        
    def test_knn_search_invalid_json(self):
        """Test /api/property/knnSearch with invalid JSON"""
        response = self.client.post('/property/knnSearch',
                                  data="not valid json",
                                  content_type='application/json')
        
        
        self.assertEqual(response.status_code, 500)

if __name__ == "__main__":
    unittest.main()