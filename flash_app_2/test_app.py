import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

import models
from app import app


class FlaskTestCase(unittest.TestCase):
    def setUp(self):
        """Set up a temporary copy of the database and Flask test client."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_db = os.path.join(self.temp_dir.name, "SQL Database.db")
        shutil.copy2(models.DATABASE, self.temp_db)

        self.orig_db = models.DATABASE
        models.DATABASE = self.temp_db

        app.config["TESTING"] = True
        self.app = app.test_client()

    def tearDown(self):
        """Restore original database path and remove temporary files."""
        models.DATABASE = self.orig_db
        self.temp_dir.cleanup()

    def test_index_page(self):
        """Test if the index page loads successfully with the correct content."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome to the HUT Database', response.data)
        self.assertIn(b'Picture1.png', response.data)

    def test_database_stats_page(self):
        """Test that the database stats page renders summary metrics."""
        response = self.app.get('/database_stats')
        self.assertEqual(response.status_code, 200)

    def test_players_and_cards_pages(self):
        """Test that the players and cards listing routes return 200."""
        self.assertEqual(self.app.get('/players').status_code, 200)
        self.assertEqual(self.app.get('/cards').status_code, 200)
        self.assertEqual(self.app.get('/search_player').status_code, 200)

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

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Player', response.data)

    def test_add_player_invalid_input(self):
        """Test form submission with invalid inputs (non-numeric values for numeric fields)."""
        response = self.app.post('/add_player', data={
            'player_name': 'Test Player',
            'ranking': 'abc',
            'points': '1500',
            'win_percentage': '75.5',
            'wins': '15',
            'losses': '5',
            'tournaments_won': '3',
            'most_points_in_tournament': '500',
            'win_streak': '5',
            'tournament_stats_id': '7'
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid input type. Please ensure all numeric fields contain valid integers or floats.', response.data)

    @patch('app.player_exists')
    @patch('app.delete_player_profile')
    @patch('app.delete_player_stats')
    @patch('app.delete_tournament_stats_by_player_name')
    def test_delete_existing_player(self, mock_delete_tournament_stats, mock_delete_player_stats, mock_delete_player_profile, mock_player_exists):
        """Test successfully deleting an existing player."""
        mock_player_exists.return_value = True

        response = self.app.post('/delete_player', data={'delete_player_name': 'John Doe'})

        mock_delete_player_profile.assert_called_once_with('John Doe')
        mock_delete_player_stats.assert_called_once_with('John Doe')
        mock_delete_tournament_stats.assert_called_once_with('John Doe')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/players', response.headers['Location'])

    def test_delete_missing_player_name(self):
        """Test attempting to delete a player without providing a name."""
        response = self.app.post('/delete_player', data={'delete_player_name': ''})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Player name is required to delete.', response.data)

    @patch('app.player_exists')
    def test_delete_nonexistent_player(self, mock_player_exists):
        """Test trying to delete a non-existent player."""
        mock_player_exists.return_value = False

        response = self.app.post('/delete_player', data={'delete_player_name': 'Nonexistent Player'})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Player does not exist in the database.', response.data)

    def test_update_card_nonexistent(self):
        """Test updating a nonexistent card returns an error message instead of redirecting."""
        response = self.app.post('/update_card', data={
            'card_name': 'NoSuchCard',
            'card_rarity': 'Base',
            'field_to_update': 'OVR',
            'new_value': '90'
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'does not exist', response.data)


if __name__ == '__main__':
    unittest.main()
