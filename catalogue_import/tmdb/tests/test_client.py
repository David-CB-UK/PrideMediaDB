
import os
import requests

from unittest.mock import Mock, patch
from django.test import SimpleTestCase
from catalogue_import.tmdb.client import TMDbClient


class TMDbClientTests(SimpleTestCase):
    """Tests for the TMDb API client."""

    @patch.dict(os.environ, {"TMDB_API_READ_ACCESS_TOKEN": ""})
    def test_client_requires_api_token(self):
        """Check that the client rejects a missing API token."""

        with self.assertRaises(ValueError):
            TMDbClient()

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_get_returns_json_response(self, mock_get):
        """Check that an API request returns JSON data."""

        expected_data = {
            "id": 47016,
            "title": "The Absolution of Anthony",
            "runtime": 13,
        }

        mock_response = Mock()
        mock_response.json.return_value = expected_data
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.get("movie/47016")

        self.assertEqual(result, expected_data)

        mock_get.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/47016",
            params=None,
            timeout=30,
        )

        mock_response.raise_for_status.assert_called_once()

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_get_passes_query_parameters(self, mock_get):
        """Check that query parameters are passed to the API request."""

        mock_response = Mock()
        mock_response.json.return_value = {"results": []}
        mock_get.return_value = mock_response

        client = TMDbClient()
        params = {"language": "en-GB", "page": 1}

        client.get("movie/47016", params=params)

        mock_get.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/47016",
            params=params,
            timeout=30,
        )

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_get_raises_error_for_failed_response(self, mock_get):
        """Check that unsuccessful API responses raise an HTTP error."""

        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "404 Client Error"
        )
        mock_get.return_value = mock_response

        client = TMDbClient()

        with self.assertRaises(requests.HTTPError):
            client.get("movie/999999999")

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_find_by_imdb_id_returns_movie_results(self, mock_get):
        """Check that an IMDb ID lookup returns matching movies."""

        expected_movie = {
            "id": 47016,
            "title": "The Absolution of Anthony",
        }

        mock_response = Mock()
        mock_response.json.return_value = {
            "movie_results": [expected_movie],
            "person_results": [],
            "tv_results": [],
        }
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.find_by_imdb_id("tt0344787")

        self.assertEqual(result, [expected_movie])

        mock_get.assert_called_once_with(
            "https://api.themoviedb.org/3/find/tt0344787",
            params={"external_source": "imdb_id"},
            timeout=30,
        )

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_find_by_imdb_id_returns_empty_list_when_no_movie_found(self, mock_get):
        """Check that an unmatched IMDb ID returns an empty list."""

        mock_response = Mock()
        mock_response.json.return_value = {
            "movie_results": [],
            "person_results": [],
            "tv_results": [],
        }
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.find_by_imdb_id("tt9999999")

        self.assertEqual(result, [])

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_find_by_imdb_id_preserves_multiple_movie_results(self, mock_get):
        """Check that all matching movie candidates are returned."""

        expected_movies = [
            {"id": 47016, "title": "The Absolution of Anthony"},
            {"id": 47017, "title": "Another Film"},
        ]

        mock_response = Mock()
        mock_response.json.return_value = {
            "movie_results": expected_movies,
            "person_results": [],
            "tv_results": [],
        }
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.find_by_imdb_id("tt0344787")

        self.assertEqual(result, expected_movies)
        self.assertEqual(len(result), 2)

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_get_movie_details_returns_movie_data(self, mock_get):
        """Check that the client requests the correct film details from TMDb."""

        expected_data = {
            "id": 47016,
            "title": "The Absolution of Anthony",
            "runtime": 13,
            "budget": 0,
        }

        mock_response = Mock()
        mock_response.json.return_value = expected_data
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.get_movie_details(47016)

        self.assertEqual(result, expected_data)

        mock_get.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/47016",
            params=None,
            timeout=30,
        )

    @patch("catalogue_import.tmdb.client.requests.Session.get")
    def test_get_movie_images_returns_artwork_data(self, mock_get):
        """Check that movie posters and backdrops are retrieved."""

        expected_data = {
            "id": 47016,
            "posters": [
                {
                    "file_path": "/poster.jpg",
                    "width": 1000,
                    "height": 1500,
                }
            ],
            "backdrops": [
                {
                    "file_path": "/backdrop.jpg",
                    "width": 1920,
                    "height": 1080,
                }
            ],
        }

        mock_response = Mock()
        mock_response.json.return_value = expected_data
        mock_get.return_value = mock_response

        client = TMDbClient()
        result = client.get_movie_images(47016)

        self.assertEqual(result, expected_data)

        mock_get.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/47016/images",
            params=None,
            timeout=30,
        )

        mock_response.raise_for_status.assert_called_once()