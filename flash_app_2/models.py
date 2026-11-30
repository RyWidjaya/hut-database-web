import os
import sqlite3
from flask import g
import re

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'SQL Database.db')

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, check_same_thread=False)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_connection(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# Initialize the database
def init_db():
    db = get_db()
    # Initialize or migrate the database schema here if needed
    db.commit()



def data_base_stats_count():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT COUNT(*) FROM PLAYER_PROFILES')
    count = cursor.fetchone()[0]  # Extract the single value from the tuple
    return count

def data_base_stats_tourn_sum():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT SUM("Tournaments Won") FROM TOURNAMENT_STATS')
    tourn_sum = cursor.fetchone()[0]  # Extract the single value from the tuple
    return tourn_sum

def data_base_stats_avg_win():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT AVG("Win") FROM PLAYER_STATS')
    avg_win = cursor.fetchone()[0]  # Extract the single value from the tuple
    return avg_win


# sqlite3 does not support collation with UTF16CI so do not use it for these 2 queries below
def data_base_stats_wins():
    db = get_db()
    cursor = db.cursor()
    # Find player with the most wins
    cursor.execute('SELECT PLAYER_PROFILES."Player Name", MAX(PLAYER_STATS."Win") FROM PLAYER_PROFILES JOIN PLAYER_STATS ON PLAYER_PROFILES."Player Name" = PLAYER_STATS."Player Name"')
    most_wins = cursor.fetchone()  # Returns a tuple (player_name, win_count)
    return most_wins

def data_base_stats_loss():
    db = get_db()
    cursor = db.cursor()
    # Find player with the least losses
    cursor.execute('SELECT PLAYER_PROFILES."Player Name", MIN(PLAYER_STATS."Loss") FROM PLAYER_PROFILES JOIN PLAYER_STATS ON PLAYER_PROFILES."Player Name" = PLAYER_STATS."Player Name"')
    least_loss = cursor.fetchone()  # Returns a tuple (player_name, loss_count)
    return least_loss


def data_base_stats_no1():
    db = get_db()
    cursor = db.cursor()
    # Find player with the highest points from PLAYER_PROFILES table
    cursor.execute('''
        SELECT "Player Name", "Points" 
        FROM PLAYER_PROFILES 
        ORDER BY "Points" DESC 
        LIMIT 1 
    ''')
    # limit 1 = returns first row
    max_points = cursor.fetchone()  # Returns a tuple (player_name, points_count)
    return max_points












# Fetch all players from PLAYER_PROFILES and related tables
def get_all_players():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT "PLAYER_PROFILES"."Player Name", "PLAYER_PROFILES"."Ranking", "Win %", "Tournaments Won", "Points", (PLAYER_STATS."Win" + PLAYER_STATS."Loss") AS "Games", "Win", "Most Points Won in a Tournament", "Win", "Loss", "Win Streak"
                       FROM PLAYER_STATS
                       INNER JOIN TOURNAMENT_STATS ON PLAYER_STATS."Tournament Stats ID" = TOURNAMENT_STATS."Tournament Stats ID"
                       INNER JOIN PLAYER_PROFILES ON PLAYER_STATS."Player Name" = PLAYER_PROFILES."Player Name"''')
    players = cursor.fetchall()
    return players



def get_player(search_term):
    db = get_db()
    cursor = db.cursor()
    query = 'SELECT * FROM PLAYER_PROFILES WHERE "Player Name" LIKE ?'
    search_pattern = '%' + search_term + '%'
    print(f"Executing query: {query} with parameter: {search_pattern}")
    cursor.execute(query, (search_pattern,))
    players = cursor.fetchall()
    print(f"Retrieved players: {players}")
    return players









def is_valid_player_name(name):
    """Validate player name."""
    return isinstance(name, str) and 1 <= len(name) <= 50 and re.match(r'^[a-zA-Z0-9_ ]+$', name)

def is_valid_ranking(ranking):
    """Validate ranking."""
    try:
        ranking = int(ranking)
        return 1 <= ranking <= 1000
    except ValueError:
        return False

def is_valid_points(points):
    """Validate points."""
    try:
        points = int(points)
        return points >= 0
    except ValueError:
        return False

def is_valid_percentage(percentage):
    """Validate win percentage."""
    try:
        percentage = float(percentage)
        return 0 <= percentage <= 100
    except ValueError:
        return False

def is_valid_stats(wins, losses, win_streak):
    """Validate stats."""
    try:
        wins = int(wins)
        losses = int(losses)
        win_streak = int(win_streak)
        return wins >= 0 and losses >= 0 and win_streak >= 0
    except ValueError:
        return False

def is_valid_tournament_id(tournament_id):
    """Validate tournament ID."""
    try:
        tournament_id = int(tournament_id)
        return tournament_id > 0
    except ValueError:
        return False
    


def add_player(player_name, ranking, points):
    if not is_valid_player_name(player_name):
        return "Invalid player name. Please enter a valid player name."
    if not is_valid_ranking(ranking):
        return "Invalid ranking. Please enter a valid ranking (1-1000)."
    if not is_valid_points(points):
        return "Invalid points. Please enter a valid number of points (0 or more)."

    db = get_db()
    cursor = db.cursor()

    # Check if the player already exists
    cursor.execute('SELECT "Player Name" FROM PLAYER_PROFILES WHERE "Player Name" = ?', (player_name,))
    existing_player = cursor.fetchone()

    if existing_player:
        return f"Player {player_name} already exists. Please enter a unique player."

    # Insert the player if it doesn't exist
    cursor.execute('''INSERT INTO PLAYER_PROFILES ("Player Name", "Ranking", "Points")
                      VALUES (?, ?, ?)''', (player_name, ranking, points))
    db.commit()
    return f"Player {player_name} added successfully."

def add_player_stats(player_name, win_percentage, wins, losses, win_streak, tournament_stats_id):
    if not is_valid_player_name(player_name):
        return "Invalid player name. Please enter a valid player name."
    if not is_valid_percentage(win_percentage):
        return "Invalid win percentage. Please enter a valid percentage (0-100)."
    if not is_valid_stats(wins, losses, win_streak):
        return "Invalid stats. Please check the values for wins, losses, and win streak."
    if not is_valid_tournament_id(tournament_stats_id):
        return "Invalid tournament ID. Please enter a valid tournament ID."

    db = get_db()
    cursor = db.cursor()

    # Check if player stats already exist
    cursor.execute('SELECT "Player Name" FROM PLAYER_STATS WHERE "Player Name" = ?', (player_name,))
    existing_stats = cursor.fetchone()

    if existing_stats:
        return f"Stats for {player_name} already exist. Please update the existing stats."

    # Insert player stats if they don't exist
    cursor.execute('''INSERT INTO PLAYER_STATS ("Player Name", "Win %", "Win", "Loss", "Win Streak", "Tournament Stats ID")
                      VALUES (?, ?, ?, ?, ?, ?)''', (player_name, win_percentage, wins, losses, win_streak, tournament_stats_id))
    db.commit()
    return f"Stats for {player_name} added successfully."

def add_tournament_stats(tournament_stats_id, tournaments_won, most_points_in_tournament):
    if not is_valid_tournament_id(tournament_stats_id):
        return "Invalid tournament ID. Please enter a valid tournament ID."
    if not isinstance(tournaments_won, int) or tournaments_won < 0:
        return "Invalid number of tournaments won. Please enter a valid number (0 or more)."
    if not isinstance(most_points_in_tournament, int) or most_points_in_tournament < 0:
        return "Invalid most points in a tournament. Please enter a valid number (0 or more)."

    db = get_db()
    cursor = db.cursor()

    # Check if tournament stats already exist
    cursor.execute('SELECT "Tournament Stats ID" FROM TOURNAMENT_STATS WHERE "Tournament Stats ID" = ?', (tournament_stats_id,))
    existing_tournament_stats = cursor.fetchone()

    if existing_tournament_stats:
        return f"Tournament stats with ID {tournament_stats_id} already exist. Please update the existing stats."

    # Insert tournament stats if they don't exist
    cursor.execute('''INSERT INTO TOURNAMENT_STATS ("Tournament Stats ID", "Tournaments Won", "Most Points Won in a Tournament")
                      VALUES (?, ?, ?)''', (tournament_stats_id, tournaments_won, most_points_in_tournament))
    db.commit()
    return f"Tournament stats for ID {tournament_stats_id} added successfully."




def get_tournament_stats_id(player_name):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT "Tournament Stats ID" FROM PLAYER_STATS
                      WHERE "Player Name" = ?''', (player_name,))
    result = cursor.fetchone()
    if result:
        return result[0]
    return None




def delete_player_profile(player_name):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM PLAYER_PROFILES WHERE "Player Name" = ?', (player_name,))
    db.commit()

def delete_player_stats(player_name):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM PLAYER_STATS WHERE "Player Name" = ?', (player_name,))
    db.commit()
    

def delete_tournament_stats_by_player_name(player_name):
    db = get_db()
    cursor = db.cursor()
    
    try:
        # Get the Tournament Stats ID(s) associated with the player
        cursor.execute("""
            SELECT ts."Tournament Stats ID"
            FROM TOURNAMENT_STATS ts
            JOIN PLAYER_STATS ps ON ts."Tournament Stats ID" = ps."Tournament Stats ID"
            WHERE ps."Player Name" = ?
        """, (player_name,))
        
        tournament_stats_ids = cursor.fetchall()  # This is a list of tuples
        print(f"Found Tournament Stats IDs for player '{player_name}': {tournament_stats_ids}")
        
        if tournament_stats_ids:
            for tournament_stats_id in tournament_stats_ids:
                tournament_stats_id = tournament_stats_id[0]  # Extract the ID from the tuple
                
                # Delete the corresponding tournament stats
                cursor.execute("""
                    DELETE FROM TOURNAMENT_STATS
                    WHERE "Tournament Stats ID" = ?
                """, (tournament_stats_id,))
                
            db.commit()
            print(f"Deleted tournament stats for player: {player_name}")
        else:
            print(f"No tournament stats found for player: {player_name}")

    except Exception as e:
        db.rollback()  # Rollback in case of error
        print(f"An error occurred while deleting tournament stats for player '{player_name}': {e}")
    finally:
        cursor.close()  # Always close the cursor






def update_player_stats(PlayerName, FieldToUpdate, NewValue):
    db = get_db()
    cursor = db.cursor()

    # Validate player name
    if not is_valid_player_name(PlayerName):
        return "Invalid player name. Please enter a valid player name."

    # Check if the player exists
    cursor.execute('SELECT "Player Name" FROM PLAYER_STATS WHERE "Player Name" = ?', (PlayerName,))
    existing_stats = cursor.fetchone()

    if not existing_stats:
        return f"Player {PlayerName} does not exist. Please enter a valid player name."

    # Convert NewValue based on the field to update
    try:
        if FieldToUpdate == 'points' or FieldToUpdate == 'ranking':
            NewValue = int(NewValue)  # Convert to int for points and ranking
        elif FieldToUpdate == 'win_percentage':
            NewValue = float(NewValue)  # Convert to float for win percentage
        elif FieldToUpdate in ['wins', 'losses', 'win_streak', 'tournaments_won', 'most_points_in_tournament']:
            NewValue = int(NewValue)  # Convert to int for other stats
    except ValueError:
        return f"Invalid value for {FieldToUpdate}. Please enter a valid number."

    # Validate based on the field to update
    if FieldToUpdate == 'points':
        if not is_valid_points(NewValue):
            return "Invalid points. Please enter a valid number of points (0 or more)."
        cursor.execute('UPDATE PLAYER_PROFILES SET "Points" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'win_percentage':
        if not is_valid_percentage(NewValue):
            return "Invalid win percentage. Please enter a valid percentage (0-100)."
        cursor.execute('UPDATE PLAYER_STATS SET "Win %" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'wins':
        if not isinstance(NewValue, int) or NewValue < 0:
            return "Invalid wins value. Please enter a valid number (0 or more)."
        cursor.execute('UPDATE PLAYER_STATS SET "Win" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'losses':
        if not isinstance(NewValue, int) or NewValue < 0:
            return "Invalid losses value. Please enter a valid number (0 or more)."
        cursor.execute('UPDATE PLAYER_STATS SET "Loss" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'ranking':
        if not is_valid_ranking(NewValue):
            return "Invalid ranking. Please enter a valid ranking (1-1000)."
        cursor.execute('UPDATE PLAYER_PROFILES SET "Ranking" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'win_streak':
        if not isinstance(NewValue, int) or NewValue < 0:
            return "Invalid win streak value. Please enter a valid number (0 or more)."
        cursor.execute('UPDATE PLAYER_STATS SET "Win Streak" = ? WHERE "Player Name" = ?', (NewValue, PlayerName))

    elif FieldToUpdate == 'tournaments_won':
        if not isinstance(NewValue, int) or NewValue < 0:
            return "Invalid number of tournaments won. Please enter a valid number (0 or more)."
        cursor.execute('UPDATE TOURNAMENT_STATS SET "Tournaments Won" = ? WHERE "Tournament Stats ID" = (SELECT "Tournament Stats ID" FROM PLAYER_STATS WHERE "Player Name" = ?)', (NewValue, PlayerName))

    elif FieldToUpdate == 'most_points_in_tournament':
        if not isinstance(NewValue, int) or NewValue < 0:
            return "Invalid points in tournament. Please enter a valid number (0 or more)."
        cursor.execute('UPDATE TOURNAMENT_STATS SET "Most Points Won in a Tournament" = ? WHERE "Tournament Stats ID" = (SELECT "Tournament Stats ID" FROM PLAYER_STATS WHERE "Player Name" = ?)', (NewValue, PlayerName))

    else:
        return "Invalid field selected."

    db.commit()
    return f"Stats for {PlayerName} updated successfully."


        


# Fetch all cards from CARD_PROFILES and related tables
def get_all_cards():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT *
                       FROM CARD_STATS
                       INNER JOIN CARD_RARITY ON CARD_STATS."Card Specs ID" = CARD_RARITY."Card Specs ID"''')
    cards = cursor.fetchall()
    return cards


# Retrieve a specific card by Card Name (partial match)
def get_card(CardName):
    db = get_db()
    cursor = db.cursor()
    # Add wildcards to search for partial matches
    query = 'SELECT * FROM CARD_PROFILES WHERE "Card Name" LIKE ?'
    cursor.execute(query, ('%' + CardName + '%',))
    card = cursor.fetchone()
    return card









def is_valid_card_name(name):
    """Validate card name."""
    return isinstance(name, str) and 1 <= len(name) <= 50 and re.match(r'^[a-zA-Z0-9_ ]+$', name)

def is_valid_stat(stat):
    """Validate general card stats (e.g., OVR, SKI, AGI, TOU, POW, GMS, REC)."""
    try:
        stat = int(stat)
        return 0 <= stat <= 100  # Example range, adjust as needed
    except ValueError:
        return False
    

def get_next_card_specs_id():
    db = get_db()
    cursor = db.cursor()

    # Get the largest Card Specs ID in the table
    cursor.execute('SELECT MAX("Card Specs ID") FROM CARD_RARITY')
    max_card_specs_id = cursor.fetchone()[0]

    if max_card_specs_id is None:
        return 1  # If no ID exists yet, return 1 as the starting point
    else:
        return max_card_specs_id + 1  # Return the next available ID



def add_card(card_name, ovr, ski, agi, tou, pow, gms, rec, card_rarity, card_specs_id):
    db = get_db()
    cursor = db.cursor()

    # Validate card details
    if not is_valid_card_name(card_name):
        return "Invalid card name. Please provide a valid card name."
    if not all([is_valid_stat(stat) for stat in [ovr, ski, agi, tou, pow, gms, rec]]):
        return "Invalid stats. All stats must be integers between 0 and 100."

    # Check if a card with the same Card Rarity and Card Name already exists
    cursor.execute('''
        SELECT 1 
        FROM CARD_STATS
        JOIN CARD_RARITY ON CARD_STATS."Card Specs ID" = CARD_RARITY."Card Specs ID"
        WHERE CARD_STATS."Card Name" = ? AND CARD_RARITY."Card Rarity" = ?
    ''', (card_name, card_rarity))
    existing_card = cursor.fetchone()

    if existing_card:
        return f"Card {card_rarity} {card_name} already exists. Please enter a unique card."

    # Insert into CARD_STATS (if not existing)
    cursor.execute('''
        INSERT INTO CARD_STATS ("Card Name", "OVR", "SKI", "AGI", "TOU", "POW", "GMS", "REC", "Card Specs ID")
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (card_name, ovr, ski, agi, tou, pow, gms, rec, card_specs_id))

    # Insert into CARD_RARITY (with the existing Card Specs ID)
    cursor.execute('''
        INSERT INTO CARD_RARITY ("Card Rarity", "Card Specs ID")
        VALUES (?, ?)
    ''', (card_rarity, card_specs_id))
    
    db.commit()
    return f"Card {card_name} added successfully."






def update_card(card_name, card_rarity, field_to_update, new_value):
    db = get_db()
    cursor = db.cursor()

    # Validate card name and rarity
    if not is_valid_card_name(card_name):
        return "Invalid card name. Please provide a valid card name."
    
    if not is_valid_card_rarity(card_rarity):
        return "Invalid card rarity. Please select a valid card rarity."

    # Check if the card exists with the given name and rarity
    cursor.execute('''SELECT CS."Card Specs ID"
                      FROM CARD_STATS CS
                      JOIN CARD_RARITY CR ON CS."Card Specs ID" = CR."Card Specs ID"
                      WHERE CS."Card Name" = ? AND CR."Card Rarity" = ?''',
                   (card_name, card_rarity))
    
    result = cursor.fetchone()
    card_specs_id = result[0] if result else None

    if not card_specs_id:
        return f"Card {card_rarity} {card_name} does not exist."

    # Convert new_value and validate based on the field to update
    integer_fields = ['OVR', 'SKI', 'AGI', 'TOU', 'POW', 'GMS', 'REC']
    if field_to_update in integer_fields:
        try:
            new_value = int(new_value)
            if new_value < 0 or new_value > 100:
                return "Please enter an integer from 0 to 100."
        except ValueError:
            return "Please enter a valid integer."

    # Update based on field to update
    if field_to_update in integer_fields:
        cursor.execute(f'''UPDATE CARD_STATS
                           SET "{field_to_update}" = ?
                           WHERE "Card Specs ID" = ?''',
                       (new_value, card_specs_id))

    else:
        return "Invalid field selected."

    db.commit()
    return f"Card {card_rarity} {card_name} successfully updated."

def is_valid_card_rarity(rarity):
    # Implement card rarity validation logic (check against valid rarities)
    valid_rarities = ['HUTS', 'TOTY', 'TOTS', 'Tag Team', 'Prime', 'Shapeshifter', 'POTM', 'Future Stars', 'Flashback', 'Base']
    return rarity in valid_rarities










    # Construct the path for the image file
    image_filename = f"{card_rarity}{card_name}.png"
    image_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'Card_images')
    image_path = os.path.join(image_dir, image_filename)

    # Delete image file if it exists (case-insensitive fallback for lowercased filenames)
    try:
        if os.path.exists(image_path):
            os.remove(image_path)
        else:
            lower_path = os.path.join(image_dir, f"{card_rarity}{card_name.lower()}.png")
            if os.path.exists(lower_path):
                os.remove(lower_path)
    except OSError as e:
        return f"Error deleting image file for '{card_name}' with rarity '{card_rarity}': {e}"

    # Proceed with the deletion from the database
    cursor.execute('DELETE FROM CARD_RARITY WHERE "Card Specs ID" = ? AND "Card Rarity" = ?', (card_specs_id, card_rarity))
    cursor.execute('DELETE FROM CARD_STATS WHERE "Card Specs ID" = ?', (card_specs_id,))

    db.commit()
    return f"Card '{card_name}' with rarity '{card_rarity}' successfully deleted, including image file."































