import unittest
from unittest.mock import patch, MagicMock
import numpy as np

# Import the service
from Service.propertyService import recommend_by_knn

class TestPropertyCustomService(unittest.TestCase):
    
    @patch("Repository.propertyRepo.execute_query")
    @patch("sklearn.neighbors.NearestNeighbors")
    def test_recommend_by_knn_success(self, mock_nn, mock_execute_query):
        """Test KNN recommendation with valid parameters"""
        # Setup mock data - Need at least 6 properties for n_neighbors=6
        mock_properties = [
            {
                'uprn': '12345',
                'address': '123 Test St',
                'postcode': 'L1 1AB',
                'current_energy_rating': 'B',
                'property_type': 'House',
                'number_bedrooms': '2',
                'total_floor_area': 100,
                'energy_consumption_current': 150,
                'liverpool_distance': 2.5,
                'energy_cost_per_year': 950
            },
            {
                'uprn': '67890',
                'address': '456 Example Rd',
                'postcode': 'L2 2CD',
                'current_energy_rating': 'A',
                'property_type': 'Flat',
                'number_bedrooms': '1',
                'total_floor_area': 80,
                'energy_consumption_current': 120,
                'liverpool_distance': 3.2,
                'energy_cost_per_year': 750
            },
            # Add more mock properties to meet n_neighbors requirement
            {
                'uprn': '11111',
                'address': '789 Other St',
                'postcode': 'L3 3EF',
                'current_energy_rating': 'C',
                'property_type': 'House',
                'number_bedrooms': '3',
                'total_floor_area': 120,
                'energy_consumption_current': 180,
                'liverpool_distance': 1.8,
                'energy_cost_per_year': 1100
            },
            {
                'uprn': '22222',
                'address': '321 Another Rd',
                'postcode': 'L4 4GH',
                'current_energy_rating': 'D',
                'property_type': 'Flat',
                'number_bedrooms': '2',
                'total_floor_area': 90,
                'energy_consumption_current': 160,
                'liverpool_distance': 4.0,
                'energy_cost_per_year': 980
            },
            {
                'uprn': '33333',
                'address': '555 Fifth St',
                'postcode': 'L5 5IJ',
                'current_energy_rating': 'B',
                'property_type': 'House',
                'number_bedrooms': '4',
                'total_floor_area': 140,
                'energy_consumption_current': 200,
                'liverpool_distance': 2.2,
                'energy_cost_per_year': 1250
            },
            {
                'uprn': '44444',
                'address': '777 Seventh Ave',
                'postcode': 'L6 6KL',
                'current_energy_rating': 'C',
                'property_type': 'Flat',
                'number_bedrooms': '1',
                'total_floor_area': 70,
                'energy_consumption_current': 130,
                'liverpool_distance': 3.5,
                'energy_cost_per_year': 850
            }
        ]
        
        # Mock SQL query result
        mock_execute_query.return_value = mock_properties
        
        # Mock KNN model and fit/kneighbors methods
        mock_model = MagicMock()
        mock_nn.return_value = mock_model
        mock_model.fit.return_value = None
        # Return indices of both properties
        mock_model.kneighbors.return_value = ([0, 0], [[0, 1, 2, 3, 4, 5]])
        
        # Test input parameters
        payload = {
            "number_bedrooms": "2",
            "current_energy_rating": "B",
            "property_type": "House",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        # Test the KNN function
        results = recommend_by_knn(payload)
        
        # Verify SQL was called with correct parameters
        mock_execute_query.assert_called_once_with(payload)
        
        # Verify KNN was called
        #mock_model.fit.assert_called_once()
        mock_model.kneighbors.assert_called_once()
        
        # Verify results are returned
        self.assertEqual(len(results), 6)  # Should return all properties
        self.assertEqual(results[0]['uprn'], '12345')

    @patch("Repository.propertyRepo.execute_query")
    def test_recommend_by_knn_no_matches(self, mock_execute_query):
        """Test KNN recommendation when no properties match criteria"""
        # Mock empty query result
        mock_execute_query.return_value = []
        
        # Test input with unlikely values
        payload = {
            "number_bedrooms": "8",
            "current_energy_rating": "A",
            "property_type": "Mansion",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "1",
            "local_authority": "E08000012" 
        }
        
        # Test KNN with no matching properties
        results = recommend_by_knn(payload)
        
        # Should return empty list
        self.assertEqual(results, [])
        
        # Query should still be called with full payload
        mock_execute_query.assert_called_once_with(payload)
    
    @patch("Repository.propertyRepo.execute_query")
    @patch("sklearn.neighbors.NearestNeighbors")
    def test_recommend_by_knn_feature_encoding(self, mock_nn, mock_execute_query):
        """Test KNN recommendation feature encoding"""
        # Setup mock data with different EPC ratings - need at least 6 properties
        mock_properties = [
            {
                'uprn': '12345',
                'current_energy_rating': 'A',
                'property_type': 'House',
                'number_bedrooms': '2',
                'total_floor_area': 100,
                'energy_consumption_current': 100
            },
            {
                'uprn': '67890',
                'current_energy_rating': 'D',
                'property_type': 'Flat',
                'number_bedrooms': '1',
                'total_floor_area': 80,
                'energy_consumption_current': 200
            },
            # Add more mock properties
            {
                'uprn': '11111',
                'current_energy_rating': 'B',
                'property_type': 'House',
                'number_bedrooms': '3',
                'total_floor_area': 120,
                'energy_consumption_current': 170
            },
            {
                'uprn': '22222',
                'current_energy_rating': 'C',
                'property_type': 'Flat',
                'number_bedrooms': '2',
                'total_floor_area': 90,
                'energy_consumption_current': 160
            },
            {
                'uprn': '33333',
                'current_energy_rating': 'E',
                'property_type': 'House',
                'number_bedrooms': '4',
                'total_floor_area': 140,
                'energy_consumption_current': 220
            },
            {
                'uprn': '44444',
                'current_energy_rating': 'F',
                'property_type': 'Flat',
                'number_bedrooms': '1',
                'total_floor_area': 70,
                'energy_consumption_current': 190
            }
        ]
        
        mock_execute_query.return_value = mock_properties
        
        # Mock KNN model
        mock_model = MagicMock()
        mock_nn.return_value = mock_model
        mock_model.fit.return_value = None
        # Use the correct number of indices for the number of neighbors
        mock_model.kneighbors.return_value = ([0], [[0, 1, 2, 3, 4, 5]])
        
        # Test input parameters
        payload = {
            "number_bedrooms": "3",
            "current_energy_rating": "C",
            "property_type": "House",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        # Call the function
        recommend_by_knn(payload)
        
        # Verify fit was called
        #mock_model.fit.assert_called_once()
        
        # Check encoding logic
        args, _ = mock_model.fit.call_args
        feature_matrix = args[0] 
        
        # Verify feature matrix shape (6 properties × feature dimensions)
        self.assertEqual(feature_matrix.shape[0], 6)
        
    @patch("Repository.propertyRepo.execute_query")    
    def test_recommend_by_knn_university_selection(self, mock_execute_query):
        """Test KNN recommendation with different university selections"""
        # Mock successful query result with empty list (we're just testing parameter passing)
        mock_execute_query.return_value = []
        
        # Test with Liverpool Hope University
        hope_payload = {
            "number_bedrooms": "2",
            "current_energy_rating": "B",
            "property_type": "House",
            "selectedUniversity": "Liverpool Hope University",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        # Call function with Hope University
        recommend_by_knn(hope_payload)
        
        # Verify Hope University was passed correctly to the query
        mock_execute_query.assert_called_with(hope_payload)
        mock_execute_query.reset_mock()
        
        # Test with Liverpool John Moores University
        jmu_payload = {
            "number_bedrooms": "2",
            "current_energy_rating": "B",
            "property_type": "House",
            "selectedUniversity": "Liverpool John Moores University",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        # Call function with JMU
        recommend_by_knn(jmu_payload)
        
        # Verify JMU was passed correctly to the query
        mock_execute_query.assert_called_with(jmu_payload)
    
    @patch("Repository.propertyRepo.execute_query")
    @patch("sklearn.neighbors.NearestNeighbors")
    @patch("sklearn.preprocessing.StandardScaler")
    def test_recommend_by_knn_standardization(self, mock_scaler, mock_nn, mock_execute_query):
        """Test that features are properly standardized before KNN processing"""
        # Setup mock data with intentionally diverse value scales
        mock_properties = [
            {
                'uprn': '12345',
                'current_energy_rating': 'B',
                'property_type': 'House',
                'number_bedrooms': '2',
                'total_floor_area': 100,     # Medium scale
                'energy_consumption_current': 5000  # Large scale
            },
            {
                'uprn': '67890',
                'current_energy_rating': 'C',
                'property_type': 'Flat',
                'number_bedrooms': '1',
                'total_floor_area': 50,      # Medium scale 
                'energy_consumption_current': 7500  # Large scale
            },
            # More properties to meet n_neighbors requirement
            {
                'uprn': '11111',
                'current_energy_rating': 'D',
                'property_type': 'House',
                'number_bedrooms': '3',
                'total_floor_area': 150,
                'energy_consumption_current': 6000
            },
            {
                'uprn': '22222',
                'current_energy_rating': 'A',
                'property_type': 'House',
                'number_bedrooms': '4',
                'total_floor_area': 200,
                'energy_consumption_current': 4500
            },
            {
                'uprn': '33333',
                'current_energy_rating': 'E',
                'property_type': 'Flat',
                'number_bedrooms': '2',
                'total_floor_area': 75,
                'energy_consumption_current': 8000
            },
            {
                'uprn': '44444',
                'current_energy_rating': 'B',
                'property_type': 'House',
                'number_bedrooms': '3',
                'total_floor_area': 120,
                'energy_consumption_current': 5500
            }
        ]
        
        # Configure query mock to return test data
        mock_execute_query.return_value = mock_properties
        
        # Setup scaler mock to return transformed data
        mock_scaler_instance = MagicMock()
        mock_scaler.return_value = mock_scaler_instance
        
        # Have the scaler return a known array when transform() is called
        standardized_features = np.array([
            [0.1, 0.2, 0.3],
            [-0.1, -0.2, -0.3],
            [0.5, 0.6, 0.7],
            [-0.5, -0.6, -0.7],
            [0.2, 0.3, 0.4],
            [-0.2, -0.3, -0.4]
        ])
        mock_scaler_instance.fit_transform.return_value = standardized_features
        
        # Configure KNN mock
        mock_model = MagicMock()
        mock_nn.return_value = mock_model
        mock_model.fit.return_value = None
        mock_model.kneighbors.return_value = ([0], [[0, 1, 2, 3, 4, 5]])
        
        # Test payload
        payload = {
            "number_bedrooms": "3",
            "current_energy_rating": "C",
            "property_type": "House",
            "selectedUniversity": "University of Liverpool",
            "maxDistance": "5",
            "local_authority": "E08000012"
        }
        
        # Execute function under test
        recommend_by_knn(payload)
        
        # Verify StandardScaler was called
        mock_scaler.assert_called_once()
        mock_scaler_instance.fit_transform.assert_called_once()
        
        # Verify KNN was called with standardized features, not raw data
        args, _ = mock_model.fit.call_args
        knn_input = args[0]
        
        # Check that the standardized matrix was passed to KNN
        np.testing.assert_array_equal(knn_input, standardized_features)
    
    @patch("Repository.propertyRepo.execute_query")
    def test_recommend_by_knn_invalid_parameters(self, mock_execute_query):
        """Test handling of invalid parameters in KNN recommendation requests"""
        # Prepare mock to return empty list to simplify test
        mock_execute_query.return_value = []
        
        # Test cases for various invalid inputs
        test_cases = [
            # Non-numeric bedroom value
            {
                "number_bedrooms": "abc",  # Should be a number
                "current_energy_rating": "B",
                "property_type": "House",
                "selectedUniversity": "University of Liverpool",
                "maxDistance": "5",
                "local_authority": "E08000012"
            },
            # Invalid energy rating
            {
                "number_bedrooms": "2",
                "current_energy_rating": "Z",  # Invalid rating
                "property_type": "House",
                "selectedUniversity": "University of Liverpool",
                "maxDistance": "5",
                "local_authority": "E08000012"
            },
            # Missing required field
            {
                "number_bedrooms": "2",
                "current_energy_rating": "B",
                "property_type": "House",
                # Missing selectedUniversity
                "maxDistance": "5",
                "local_authority": "E08000012"
            },
            # Invalid distance
            {
                "number_bedrooms": "2",
                "current_energy_rating": "B",
                "property_type": "House",
                "selectedUniversity": "University of Liverpool",
                "maxDistance": "-5",  # Negative distance
                "local_authority": "E08000012"
            }
        ]
        
        # Test each invalid case
        for i, test_payload in enumerate(test_cases):
            with self.subTest(f"Invalid parameter case {i+1}"):
                # Call function with invalid parameters
                result = recommend_by_knn(test_payload)
                
                # Verify function returns empty list for all invalid cases
                self.assertEqual(result, [])
    
    
if __name__ == '__main__':
    unittest.main()