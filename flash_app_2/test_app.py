import unittest
from app import app  # Ensure the app and necessary imports are in place
from unittest.mock import patch

class FlaskTestCase(unittest.TestCase):
    def setUp(self):
        """Set up the testing environment before each test."""
        self.app = app.test_client()
        self.app.testing = True

    # Test the index page route
    def test_index_page(self):
        """Test if the index page loads successfully with the correct content."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome to the HUT Database', response.data)  
        self.assertIn(b'Picture1.png', response.data)

    # Test the add_player route for successful submission
    def test_add_player_success(self):
        """Test adding a new player successfully with valid data."""
        response = self.app.post('/add_player', data={
            'player_name': 'Test Player',
            'ranking': '10',
            'points': '1500',
            'win_percentage': '75.5',
            'wins': '15',
            'losses': '5',
            'tournaments_won': '3',
            'most_points_in_tournament': '500',
            'win_streak': '5',
            'tournament_stats_id': '7'
        }, follow_redirects=True)
        
        # Ensure the player is added and the user is redirected
        self.assertEqual(response.status_code, 200)

    def test_add_player_invalid_input(self):
        """Test form submission with invalid inputs (non-numeric values for numeric fields)."""
        response = self.app.post('/add_player', data={
            'player_name': 'Test Player',
            'ranking': 'abc',  # Invalid input
            'points': '1500',
            'win_percentage': '75.5',
            'wins': '15',
            'losses': '5',
            'tournaments_won': '3',
            'most_points_in_tournament': '500',
            'win_streak': '5',
            'tournament_stats_id': '7'
        })
        
        # Ensure the form re-renders with an error message for invalid input
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid input type. Please ensure all numeric fields contain valid integers or floats.', response.data)



    # Test player deletion route, mocking related functions
    @patch('app.player_exists')
    @patch('app.delete_player_profile')
    @patch('app.delete_player_stats')
    @patch('app.delete_tournament_stats_by_player_name')
    def test_delete_existing_player(self, mock_delete_tournament_stats, mock_delete_player_stats, mock_delete_player_profile, mock_player_exists):
        """Test successfully deleting an existing player."""
        # Mock the player_exists function to return True, indicating the player exists
        mock_player_exists.return_value = True
        
        # Send a POST request to delete a player
        response = self.app.post('/delete_player', data={'delete_player_name': 'John Doe'})
        
        # Verify the delete functions were called with the correct player name
        mock_delete_player_profile.assert_called_once_with('John Doe')
        mock_delete_player_stats.assert_called_once_with('John Doe')
        mock_delete_tournament_stats.assert_called_once_with('John Doe')

        # Ensure the user is redirected to the all players page
        self.assertEqual(response.status_code, 302)
        self.assertIn('/players', response.headers['Location'])

    def test_delete_missing_player_name(self):
        """Test attempting to delete a player without providing a name."""
        response = self.app.post('/delete_player', data={'delete_player_name': ''})
        
        # Ensure the form re-renders with an error for missing player name
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Player name is required to delete.', response.data)

    @patch('app.player_exists')
    def test_delete_nonexistent_player(self, mock_player_exists):
        """Test trying to delete a non-existent player."""
        # Mock player_exists to return False, simulating the player doesn't exist
        mock_player_exists.return_value = False

        # Send a POST request with a non-existent player name
        response = self.app.post('/delete_player', data={'delete_player_name': 'Nonexistent Player'})
        
        # Ensure the form re-renders with the appropriate error message
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Player does not exist in the database.', response.data)

if __name__ == '__main__':
    unittest.main()



        
        
        #