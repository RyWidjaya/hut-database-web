import os
from flask import Flask, render_template, request, redirect, url_for, g
from models import *

app = Flask(__name__)

# Initialize the database within the application context
with app.app_context():
    init_db()

# Define routes and view functions
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/database_stats')
def database_stats():
    count = data_base_stats_count()
    tourn_sum = data_base_stats_tourn_sum()
    avg_win = data_base_stats_avg_win()
    most_wins = data_base_stats_wins()
    least_loss = data_base_stats_loss()
    max_points = data_base_stats_no1()
    return render_template('database_stats.html', 
                           count=count, 
                           tourn_sum=tourn_sum, 
                           avg_win=avg_win, 
                           most_wins=most_wins, 
                           least_loss=least_loss,
                           max_points=max_points)





@app.route('/players', methods=['GET'])
def show_all_players():
    search_query = request.args.get('search', '').lower()
    players = get_all_players()  # Fetch all players

    if search_query:
        # Filter players by the search query
        players = [player for player in players if search_query in player['Player Name'].lower()]

    # Sort players by ranking in descending order
    players.sort(key=lambda player: player['Ranking'], reverse=False)

    return render_template('users.html', players=players)


@app.route('/search_player', methods=['GET', 'POST'])
def search_player():
    if request.method == 'GET':
        return render_template('search_player.html')
    else:
        player_name = request.form['player_name']
        player = get_player(player_name)
        if player:
            return render_template('player_details.html', player=player)
        else:
            return render_template('search_player.html', error_message="Player not found.")


@app.route('/player/search', methods=['GET'])
def show_player_details():
    player_name = request.args.get('player_name')
    player = get_player(player_name)
    if player:
        return render_template('player_details.html', player=player)
    else:
        return render_template('error.html', error_message="Player not found.")



def get_next_tournament_id():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT MAX("Tournament Stats ID") FROM TOURNAMENT_STATS')
    max_id = cursor.fetchone()[0]
    next_tournament_id = int((max_id or 0)) + 1
    return next_tournament_id


def get_next_cardspecs_id():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT MAX("Card Specs ID") FROM CARD_STATS')
    max_id = cursor.fetchone()[0]
    next_cardspecs_id = int((max_id or 0)) + 1
    return next_cardspecs_id









@app.route('/add_player', methods=['GET', 'POST'])
def add_player_page():
    error_message = None  # Initialize error_message as None

    # Get the next available tournament_stats_id
    next_tournament_id = get_next_tournament_id()

    if request.method == 'POST':
        player_name = request.form['player_name']
        ranking = request.form['ranking']
        points = request.form['points']
        win_percentage = request.form['win_percentage']
        wins = request.form['wins']
        losses = request.form['losses']
        tournaments_won = request.form['tournaments_won']
        most_points_in_tournament = request.form['most_points_in_tournament']
        win_streak = request.form['win_streak']
        tournament_stats_id = request.form['tournament_stats_id']

        try:
            ranking = int(ranking)
            points = int(points)
            win_percentage = float(win_percentage)
            wins = int(wins)
            losses = int(losses)
            tournaments_won = int(tournaments_won)
            most_points_in_tournament = int(most_points_in_tournament)
            win_streak = int(win_streak)
            tournament_stats_id = int(tournament_stats_id)
        except ValueError:
            error_message = "Invalid input type. Please ensure all numeric fields contain valid integers or floats."
            return render_template('edit_player.html', error_message=error_message, next_tournament_id=next_tournament_id)

        # Add to PLAYER_PROFILES
        profile_message = add_player(player_name, ranking, points)
        if "Invalid" in profile_message or "already exists" in profile_message:
            error_message = profile_message
            return render_template('edit_player.html', error_message=error_message, next_tournament_id=next_tournament_id)

        # Add to PLAYER_STATS
        stats_message = add_player_stats(player_name, win_percentage, wins, losses, win_streak, tournament_stats_id)
        if "Invalid" in stats_message or "already exists" in stats_message:
            error_message = stats_message
            return render_template('edit_player.html', error_message=error_message, next_tournament_id=next_tournament_id)

        # Add to TOURNAMENT_STATS
        tournament_message = add_tournament_stats(tournament_stats_id, tournaments_won, most_points_in_tournament)
        if "Invalid" in tournament_message or "already exists" in tournament_message:
            error_message = tournament_message
            return render_template('edit_player.html', error_message=error_message, next_tournament_id=next_tournament_id)

        return redirect(url_for('show_all_players'))

    return render_template('edit_player.html', error_message=error_message, next_tournament_id=next_tournament_id)




@app.route('/delete_player', methods=['POST'])
def delete_player():
    player_name = request.form.get('delete_player_name')

    if not player_name:
        # Handle the case where the 'delete_player_name' field is missing
        return render_template('edit_player.html', delete_error_message="Player name is required to delete.")

    #Check if the player exists
    if not player_exists(player_name):
          error_message = "Player does not exist in the database."
          return render_template('edit_player.html', delete_error_message=error_message)

    # Call your function to delete the player and their associated data
    delete_tournament_stats_by_player_name(player_name)
    delete_player_stats(player_name)
    delete_player_profile(player_name)

    # You might want to redirect or render a template after deletion
    return redirect(url_for('show_all_players'))


def player_exists(player_name):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT 1 FROM PLAYER_PROFILES WHERE "Player Name" = ?', (player_name,))
    return cursor.fetchone() is not None
    




@app.route('/update_player_stats', methods=['GET', 'POST'])
def update_player_stats_page():
    error_message = None  # Initialize error_message as None

    if request.method == 'POST':
        player_name = request.form['player_name']
        field_to_update = request.form['field_to_update']
        new_value = request.form['new_value']

        # Check if the player exists
        if not player_exists(player_name):
            error_message = "Player does not exist in the database."
            return render_template('edit_player.html', update_error_message=error_message)
        
        # Update player stats
        update_message = update_player_stats(player_name, field_to_update, new_value)
        
        if "Invalid" in update_message:
            error_message = update_message  # Set the error_message if an invalid field or value is selected
            return render_template('edit_player.html', update_error_message=error_message)
        
        return redirect(url_for('show_all_players'))

    return render_template('edit_player.html', update_error_message=error_message)





















@app.route('/cards', methods=['GET'])
def show_all_cards():
    search_query = request.args.get('search', '').lower()
    cards = get_all_cards()  # Fetch all cards

    if search_query:
        # Filter cards by the search query
        cards = [card for card in cards if search_query in card['Card Name'].lower()]

    return render_template('cards.html', cards=cards)



@app.route('/search_card', methods=['GET', 'POST'])
def search_card():
    if request.method == 'GET':
        return redirect(url_for('show_all_cards'))
    card_name = request.form.get('card_name', '').strip()
    return redirect(url_for('show_all_cards', search=card_name))












@app.route('/add_card', methods=['GET', 'POST'])
def add_card_page():
    error_message = None  # Initialize error_message as None

    # Get the next available card_specs_id
    next_card_specs_id = get_next_card_specs_id()

    if request.method == 'POST':
        card_name = request.form['card_name']
        ovr = request.form['ovr']
        ski = request.form['ski']
        agi = request.form['agi']
        tou = request.form['tou']
        pow = request.form['pow']
        gms = request.form['gms']
        rec = request.form['rec']
        card_rarity = request.form['card_rarity']
        card_specs_id = request.form['card_specs_id']

        try:
            ovr = int(ovr)
            ski = int(ski)
            agi = int(agi)
            tou = int(tou)
            pow = int(pow)
            gms = int(gms)
            rec = int(rec)
            card_specs_id = int(card_specs_id)
        except ValueError:
            error_message = "Invalid input type. Please ensure all numeric fields contain valid integers."
            return render_template('edit_card.html', error_message=error_message, next_card_specs_id=next_card_specs_id)

        # Handle file upload
        file = request.files.get('card_image')
        if file and file.filename.lower().endswith('.png'):
            upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'Card_images')
            os.makedirs(upload_dir, exist_ok=True)
            image_path = os.path.join(upload_dir, os.path.basename(file.filename))
            file.save(image_path)
        else:
            error_message = "Invalid image file. Please upload a PNG image."
            return render_template('edit_card.html', error_message=error_message, next_card_specs_id=next_card_specs_id)

        # Add the card to the database (without image filename)
        result_message = add_card(card_name, ovr, ski, agi, tou, pow, gms, rec, card_rarity, card_specs_id)
        if "Invalid" in result_message or "already exists" in result_message:
            error_message = result_message
            return render_template('edit_card.html', error_message=error_message, next_card_specs_id=next_card_specs_id)

        # Redirect to the show all cards page upon successful submission
        return redirect(url_for('show_all_cards'))

    return render_template('edit_card.html', error_message=error_message, next_card_specs_id=next_card_specs_id)




@app.route('/update_card', methods=['GET', 'POST'])
def update_card_page():
    update_error_message = None

    if request.method == 'POST':
        card_name = request.form['card_name']
        card_rarity = request.form['card_rarity']
        field_to_update = request.form['field_to_update']
        new_value = request.form['new_value']

        # Update the card details
        update_message = update_card(card_name, card_rarity, field_to_update, new_value)
        if any(err in update_message for err in ("does not exist", "valid", "integer", "Invalid")):
            update_error_message = update_message
            return render_template('edit_card.html', update_error_message=update_error_message)


    return redirect(url_for('show_all_cards'))











@app.route('/delete_card', methods=['POST'])
def delete_card_page():
    card_name = request.form.get('card_name')
    card_rarity = request.form.get('card_rarity')
    delete_error_message = None  # Initialize error message variable

    # Check if both fields are provided
    if not card_name or not card_rarity:
        delete_error_message = "Both card name and rarity are required to delete."
        return render_template('edit_card.html', delete_error_message=delete_error_message)

    # Call the delete_card function and handle the message
    delete_message = delete_card(card_name, card_rarity)

    if "does not exist" in delete_message:
        delete_error_message = delete_message
        return render_template('edit_card.html', delete_error_message=delete_error_message)
    
    # Redirect to the list of all cards if deletion was successful
    return redirect(url_for('show_all_cards'))
























# Ensure the database connection is closed after each request
@app.teardown_appcontext
def teardown(exception):
    close_connection(exception)

app.config["TESTING"] = True

if __name__ == '__main__':
    app.run(debug=True)