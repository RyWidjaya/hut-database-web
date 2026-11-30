# HUT Database Web App

A Flask + SQLite web application for managing **HUT** players, tournament stats, and custom cards.

Originally built in **2024** as a side project (one of my first web app projects), and cleaned up for GitHub in 2026.

## Features

- **Database Stats (`/database_stats`)** — Summary metrics across players, wins, losses, points, and tournaments.
- **Players (`/players`, `/add_player`, `/search_player`)** — View rankings, search players, add new players, update stats, and delete players.
- **Cards (`/cards`, `/add_card`, `/update_card`, `/delete_card`)** — Browse cards with rarity artwork, upload new card PNGs, and edit/delete cards.
- **Unit Tests** — `unittest` suite in `flash_app_2/test_app.py`.

## Screenshots

### Home
![Home](docs/screenshots/home.png)

### Players Leaderboard
![Players Leaderboard](docs/screenshots/players.png)

### Cards Gallery
![Cards Gallery](docs/screenshots/cards.png)

### Database Statistics
![Database Statistics](docs/screenshots/stats.png)

## Running Locally

```bash
pip install -r requirements.txt
cd flash_app_2
python app.py
```

Run tests:
```bash
cd flash_app_2
python -m unittest test_app.py -v
```
