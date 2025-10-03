from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import json
import os
from datetime import datetime
import threading
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fast_finger_secret_key')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global state
game_state = {
    'active': False,
    'first_team': None,
    'teams': ['Team A', 'Team B', 'Team C', 'Team D', 'Team E', 'Team F'],
    'logs': [],
    'connected_clients': 0,
    'total_buzzes': 0,
    'session_start': None,
    'current_round_rankings': [],  # Track rankings for current round
    'all_time_rankings': {},  # Track all-time rankings for each team
    'team_scores': {},  # Store manual scores for each team
    'scores_submitted': False  # Track if scores have been submitted
}

# Poll state - DISABLED
# poll_state = {
#     'active': False,
#     'question': '',
#     'options': [],
#     'votes': {},
#     'total_votes': 0,
#     'voted_devices': set()  # Track devices that have already voted
# }

# File paths
DATA_FILE = 'data.json'

def load_data():
    """Load data from JSON file"""
    global game_state
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                game_state.update(data)
        except:
            # If file is corrupted, use defaults
            save_data()
    else:
        save_data()

def save_data():
    """Save data to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(game_state, f, indent=2)

def add_log(team_name, rank=None):
    """Add a log entry with ranking information"""
    log_entry = {
        'team': team_name,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'round': len(game_state['logs']) + 1,
        'rank': rank
    }
    game_state['logs'].append(log_entry)
    game_state['total_buzzes'] += 1
    
    # Update all-time rankings
    if team_name not in game_state['all_time_rankings']:
        game_state['all_time_rankings'][team_name] = {
            'total_wins': 0,
            'total_rounds': 0,
            'average_rank': 0,
            'rank_history': []
        }
    
    team_stats = game_state['all_time_rankings'][team_name]
    team_stats['total_rounds'] += 1
    if rank:
        team_stats['rank_history'].append(rank)
        if rank == 1:
            team_stats['total_wins'] += 1
        # Calculate average rank
        team_stats['average_rank'] = sum(team_stats['rank_history']) / len(team_stats['rank_history'])
    
    save_data()

# Load data on startup
load_data()

# Clear first_team on startup to ensure continuous play
game_state['first_team'] = None
game_state['current_round_rankings'] = []
save_data()

@app.route('/')
def index():
    """Redirect to admin panel"""
    return render_template('admin.html')

@app.route('/admin')
def admin():
    """Admin panel"""
    return render_template('admin.html')

@app.route('/display')
def display():
    """Display screen"""
    return render_template('display.html')

@app.route('/buzz')
@app.route('/buzz/<int:team_index>')
def buzz(team_index=None):
    """User buzz-in page - can show all teams or specific team"""
    return render_template('buzz.html', team_index=team_index)

# DISABLED: Audience poll page
# @app.route('/poll')
# def poll():
#     """Audience poll page"""
#     return render_template('poll.html')

# DISABLED: Poll admin page
# @app.route('/poll-admin')
# def poll_admin():
#     """Poll admin page"""
#     return render_template('poll-admin.html')

@app.route('/api/teams', methods=['GET'])
def get_teams():
    """Get all teams"""
    return jsonify(game_state['teams'])

@app.route('/api/teams', methods=['POST'])
def update_teams():
    """Update team names"""
    global game_state
    teams = request.json.get('teams', [])
    if len(teams) == 6:
        game_state['teams'] = teams
        save_data()
        socketio.emit('teams_updated', {'teams': teams})
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Must have exactly 6 teams'})

@app.route('/api/scores', methods=['POST'])
def submit_scores():
    """Submit manual scores for teams"""
    global game_state
    
    try:
        data = request.json
        print(f"DEBUG: Received scores data: {data}")
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'})
        
        # Store scores in game state
        game_state['team_scores'] = data
        game_state['scores_submitted'] = True
        
        save_data()
        
        # Emit to all connected clients
        socketio.emit('scores_submitted', {
            'scores': data,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
        print(f"DEBUG: Scores submitted successfully, team_scores now: {game_state['team_scores']}")
        return jsonify({'success': True, 'message': 'Scores submitted successfully'})
        
    except Exception as e:
        print(f"DEBUG: Error in submit_scores: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/announce', methods=['POST'])
def announce_winners():
    """Announce winners based on current rankings or scores"""
    global game_state
    
    try:
        # Get current rankings
        rankings = game_state['current_round_rankings']
        print(f"DEBUG: Current rankings: {rankings}")
        
        # Get scores if available
        scores = game_state.get('team_scores', {})
        print(f"DEBUG: Team scores: {scores}")
        
        # If no rankings but we have scores, create rankings from scores
        if not rankings and scores:
            print("DEBUG: No rankings but have scores, creating rankings from scores")
            team_names = game_state.get('teams', ['Team A', 'Team B', 'Team C', 'Team D', 'Team E', 'Team F'])
            
            # Create rankings from scores (higher score = better rank)
            score_rankings = []
            for team_index, score in scores.items():
                team_index = int(team_index)
                if team_index < len(team_names):
                    score_rankings.append({
                        'team': team_names[team_index],
                        'score': score,
                        'rank': 0,  # Will be set after sorting
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
            
            # Sort by score (highest first) and assign ranks
            score_rankings.sort(key=lambda x: x['score'], reverse=True)
            for i, ranking in enumerate(score_rankings):
                ranking['rank'] = i + 1
            
            rankings = score_rankings
            print(f"DEBUG: Created rankings from scores: {rankings}")
        
        if not rankings:
            print("DEBUG: No rankings or scores found, returning error")
            return jsonify({'success': False, 'error': 'No teams have buzzed in yet and no scores provided'})
        
        # Sort rankings by rank (1st, 2nd, 3rd, etc.)
        sorted_rankings = sorted(rankings, key=lambda x: x['rank'])
        print(f"DEBUG: Sorted rankings: {sorted_rankings}")
        
        # Emit winners announcement to all clients
        announcement_data = {
            'rankings': sorted_rankings,
            'scores': scores,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        print(f"DEBUG: Emitting winners_announced event with data: {announcement_data}")
        socketio.emit('winners_announced', announcement_data)
        
        # Add log entry
        winner = sorted_rankings[0]['team'] if sorted_rankings else 'Unknown'
        add_log(f'Winners announced! Winner: {winner}', 0)
        
        return jsonify({
            'success': True, 
            'message': 'Winners announced successfully',
            'rankings': sorted_rankings
        })
        
    except Exception as e:
        print(f"DEBUG: Error in announce_winners: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/test-winners', methods=['POST'])
def test_winners():
    """Test endpoint to manually trigger winners announcement"""
    global game_state
    
    # Create test rankings if none exist
    if not game_state['current_round_rankings']:
        test_rankings = [
            {'team': 'Team A', 'rank': 1, 'timestamp': '2024-01-01 12:00:00'},
            {'team': 'Team B', 'rank': 2, 'timestamp': '2024-01-01 12:01:00'},
            {'team': 'Team C', 'rank': 3, 'timestamp': '2024-01-01 12:02:00'}
        ]
        game_state['current_round_rankings'] = test_rankings
        print(f"DEBUG: Created test rankings: {test_rankings}")
    
    # Emit test winners announcement
    announcement_data = {
        'rankings': game_state['current_round_rankings'],
        'scores': game_state.get('team_scores', {}),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    print(f"DEBUG: Emitting test winners_announced event with data: {announcement_data}")
    socketio.emit('winners_announced', announcement_data)
    
    return jsonify({'success': True, 'message': 'Test winners announcement sent'})

@app.route('/api/start', methods=['POST'])
def start_game():
    """Start the Fast Finger game"""
    global game_state  # poll_state removed - DISABLED
    
    # DISABLED: Stop poll if active
    # if poll_state['active']:
    #     poll_state['active'] = False
    #     socketio.emit('poll_stopped')
    
    game_state['active'] = True
    game_state['first_team'] = None
    game_state['current_round_rankings'] = []  # Reset current round rankings
    save_data()
    socketio.emit('game_started')
    socketio.emit('game_state', game_state)
    return jsonify({'success': True})

@app.route('/api/stop', methods=['POST'])
def stop_game():
    """Stop the Fast Finger game"""
    global game_state
    game_state['active'] = False
    game_state['first_team'] = None
    save_data()
    socketio.emit('game_stopped')
    socketio.emit('game_state', game_state)
    return jsonify({'success': True})

@app.route('/api/reset', methods=['POST'])
def reset_game():
    """Reset the game state"""
    global game_state
    game_state['active'] = True
    game_state['first_team'] = None
    game_state['current_round_rankings'] = []  # Clear current round rankings
    game_state['team_scores'] = {}  # Clear team scores
    game_state['scores_submitted'] = False  # Reset scores submitted flag
    save_data()
    socketio.emit('game_reset')
    return jsonify({'success': True})



@app.route('/api/get-scores', methods=['GET'])
def get_scores():
    """Get current team scores"""
    global game_state
    return jsonify({
        'scores': game_state['team_scores'],
        'submitted': game_state['scores_submitted']
    })

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get game logs"""
    return jsonify(game_state['logs'])

@app.route('/api/logs', methods=['DELETE'])
def delete_logs():
    """Delete all game logs"""
    global game_state
    game_state['logs'] = []
    game_state['total_buzzes'] = 0
    save_data()
    return jsonify({'success': True, 'message': 'All logs deleted successfully'})

@app.route('/api/game-state', methods=['GET'])
def get_game_state():
    """Get current game state"""
    return jsonify(game_state)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get game statistics"""
    stats = {
        'rounds_played': len(game_state['logs']),
        'total_buzzes': game_state['total_buzzes'],
        'connected_clients': game_state['connected_clients'],
        'session_start': game_state['session_start'],
        # DISABLED: Poll data
        # 'poll_total_votes': poll_state['total_votes'],
        # 'poll_active': poll_state['active'],
        'current_rankings': game_state['current_round_rankings'],
        'all_time_rankings': game_state['all_time_rankings']
    }
    return jsonify(stats)

# DISABLED: Poll API endpoints
# @app.route('/api/poll', methods=['GET'])
# def get_poll():
#     """Get current poll state"""
#     # Convert set to list for JSON serialization
#     poll_data = poll_state.copy()
#     poll_data['voted_devices'] = list(poll_state['voted_devices'])
#     return jsonify(poll_data)

# DISABLED: Create poll
# @app.route('/api/poll', methods=['POST'])
# def create_poll():
#     """Create a new poll"""
#     global poll_state, game_state
#     
#     # Stop Fast Finger game if active
#     if game_state['active']:
#         game_state['active'] = False
#         game_state['first_team'] = None
#         save_data()
#         socketio.emit('game_stopped')
#         socketio.emit('game_state', game_state)
#     
#     data = request.json
#     poll_state = {
#         'active': True,
#         'question': data.get('question', ''),
#         'options': data.get('options', []),
#         'votes': {str(i): 0 for i in range(len(data.get('options', [])))},
#         'total_votes': 0,
#         'voted_devices': set()
#     }
#     # Convert set to list for JSON serialization
#     poll_data = poll_state.copy()
#     poll_data['voted_devices'] = list(poll_state['voted_devices'])
#     socketio.emit('poll_created', poll_data)
#     return jsonify({'success': True})

# DISABLED: Vote on poll
# @app.route('/api/poll/vote', methods=['POST'])
# def vote_poll():
#     """Vote on poll"""
#     global poll_state
#     if not poll_state['active']:
#         return jsonify({'success': False, 'error': 'No active poll'})
#     
#     # Get device identifier (IP + User Agent)
#     device_id = request.remote_addr + request.headers.get('User-Agent', '')
#     
#     # Check if device has already voted
#     if device_id in poll_state['voted_devices']:
#         return jsonify({'success': False, 'error': 'This device has already voted'})
#     
#     data = request.json
#     option_index = str(data.get('option'))
#     
#     if option_index in poll_state['votes']:
#         poll_state['votes'][option_index] += 1
#         poll_state['total_votes'] += 1
#         poll_state['voted_devices'].add(device_id)
#         # Convert set to list for JSON serialization
#         poll_data = poll_state.copy()
#         poll_data['voted_devices'] = list(poll_state['voted_devices'])
#         socketio.emit('poll_updated', poll_data)
#         return jsonify({'success': True})
#     
#     return jsonify({'success': False, 'error': 'Invalid option'})

# DISABLED: Stop poll
# @app.route('/api/poll/stop', methods=['POST'])
# def stop_poll():
#     """Stop the poll"""
#     global poll_state
#     poll_state['active'] = False
#     socketio.emit('poll_stopped')
#     return jsonify({'success': True})

# DISABLED: Reset poll
# @app.route('/api/poll/reset', methods=['POST'])
# def reset_poll():
#     """Reset poll"""
#     global poll_state
#     poll_state = {
#         'active': False,
#         'question': '',
#         'options': [],
#         'votes': {},
#         'total_votes': 0,
#         'voted_devices': set()
#     }
#     socketio.emit('poll_reset')
#     return jsonify({'success': True})

@app.route('/api/buzz', methods=['POST'])
def buzz_in():
    """Handle team buzz-in with ranking system"""
    global game_state
    
    # Validate request data
    if not request.json:
        return jsonify({'success': False, 'error': 'Invalid request data'})
    
    team_index = request.json.get('team_index')
    
    # Validate team_index
    if team_index is None:
        return jsonify({'success': False, 'error': 'Team index is required'})
    
    try:
        team_index = int(team_index)
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': 'Invalid team index'})
    
    if not game_state['active']:
        return jsonify({'success': False, 'error': 'Game not active'})
    
    if 0 <= team_index < 6:
        team_name = game_state['teams'][team_index]
        
        # Check if team has already voted in current round
        for ranking in game_state['current_round_rankings']:
            if ranking['team_index'] == team_index:
                return jsonify({'success': False, 'error': f'{team_name} has already voted in this round'})
        
        # Add to current round rankings
        rank = len(game_state['current_round_rankings']) + 1
        game_state['current_round_rankings'].append({
            'team': team_name,
            'team_index': team_index,
            'rank': rank,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
        # Add log entry for this team
        add_log(team_name, rank)
        
        # Keep game active - only admin can stop the game
        # Game continues indefinitely until manually stopped
        
        save_data()
        
        # Emit to all connected clients
        total_buzzes = len(game_state['current_round_rankings'])
        socketio.emit('team_buzzed', {
            'team': team_name,
            'team_index': team_index,
            'rank': rank,
            'current_rankings': game_state['current_round_rankings'],
            'is_winner': rank == 1,
            'total_buzzes': total_buzzes,
            'game_active': game_state['active']
        })
        
        # Note: Winners announcement is now manual only
        # No automatic announcement when all teams buzz
        
        return jsonify({
            'success': True, 
            'team': team_name, 
            'rank': rank,
            'current_rankings': game_state['current_round_rankings']
        })
    
    return jsonify({'success': False, 'error': 'Invalid team index'})

@socketio.on('buzz_in')
def handle_buzz_in(data):
    """Handle team buzz-in via socket"""
    global game_state
    
    # Validate request data
    if not data:
        emit('buzz_result', {'success': False, 'error': 'Invalid request data'})
        return
    
    team_name = data.get('team')
    
    # Find team index by name
    team_index = None
    for i, team in enumerate(game_state['teams']):
        if team == team_name:
            team_index = i
            break
    
    if team_index is None:
        emit('buzz_result', {'success': False, 'error': 'Team not found'})
        return
    
    if not game_state['active']:
        emit('buzz_result', {'success': False, 'error': 'Game not active'})
        return
    
    if 0 <= team_index < 6:
        # Check if team has already voted in current round
        for ranking in game_state['current_round_rankings']:
            if ranking['team_index'] == team_index:
                emit('buzz_result', {'success': False, 'error': f'{team_name} has already voted in this round'})
                return
        
        # Add to current round rankings
        rank = len(game_state['current_round_rankings']) + 1
        game_state['current_round_rankings'].append({
            'team': team_name,
            'team_index': team_index,
            'rank': rank,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
        # Add log entry for this team
        add_log(team_name, rank)
        
        save_data()
        
        # Emit to all connected clients
        total_buzzes = len(game_state['current_round_rankings'])
        socketio.emit('team_buzzed', {
            'team': team_name,
            'team_index': team_index,
            'rank': rank,
            'current_rankings': game_state['current_round_rankings'],
            'is_winner': rank == 1,
            'total_buzzes': total_buzzes,
            'game_active': game_state['active']
        })
        
        # Send buzz result back to the buzzing team
        emit('buzz_result', {
            'success': True, 
            'team': team_name, 
            'rank': rank,
            'current_rankings': game_state['current_round_rankings']
        })
    else:
        emit('buzz_result', {'success': False, 'error': 'Invalid team index'})

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    global game_state
    game_state['connected_clients'] += 1
    if game_state['session_start'] is None:
        game_state['session_start'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    emit('game_state', game_state)
    socketio.emit('client_count', {'count': game_state['connected_clients']})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    global game_state
    game_state['connected_clients'] = max(0, game_state['connected_clients'] - 1)
    socketio.emit('client_count', {'count': game_state['connected_clients']})

if __name__ == '__main__':
    # Get configuration from environment variables
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5034))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    # Run on localhost for offline use
    # Use 127.0.0.1 for localhost-only access, or 0.0.0.0 for local network access
    socketio.run(app, debug=debug, host=host, port=port, allow_unsafe_werkzeug=True)
