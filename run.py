import os
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask import request
from datetime import datetime

from app import create_app

config_name = os.getenv('FLASK_CONFIG')
app = create_app('development')
socketio = SocketIO(app)

# Constants
MAX_MESSAGES_PER_CHANNEL = 100

# Helper function to get current timestamp
def get_timestamp():
    """Generate current timestamp for messages"""
    return datetime.now().strftime("%H:%M, %m/%d/%Y")

# ============================================================================
# IMPORTANT: Global state management
# ============================================================================
# These global variables store application state in memory.
#
# LIMITATIONS:
# - Data is lost when the server restarts
# - Does NOT work with multiple server processes (e.g., with gunicorn workers)
# - NOT suitable for production deployment
#
# FOR PRODUCTION, you should use:
# - Redis with Flask-SocketIO's Redis message queue support
# - A database (PostgreSQL, MongoDB, etc.) for persistent storage
# - Flask-Session with Redis backend for session management
# ============================================================================

# Global variable to store messages (per channel)
message_history = {
    '#main': [{
        'body'     : 'Welcome to flackroom!', 'sender_sid': 'falckbot001', 'sender_name': 'flackbot',
        'timestamp': get_timestamp(), 'recipient_name': 'superflacker', 'channel': '#main'
    }]
}
# Global variable to store channels
open_channels = ['#main']
# Global variable to store active users
flackers = {}


def is_empty(d):
    # Method to check if dictionary is empty
    if d:
        return False
    else:
        return True


@socketio.on('login_flacker')
def get_flacker(data):
    # Method to Register flacker and respond with sid
    try:
        flacker_name = data.get('flacker_name', '')
        if not flacker_name:
            return

        # Sanitize username
        from markupsafe import escape
        flacker_name = str(escape(flacker_name))

        flacker_sid = request.sid
        if flacker_name not in flackers:
            flackers[flacker_name] = []

        flacker = {'flacker_name': flacker_name, 'flacker_sid': flacker_sid}
        # For this project, since Authentication is not a requirement, I will assume the user/tester
        # will keep using the same username, and  just re-assign a new sid for each session
        flackers[flacker_name] = flacker
        print(flackers)
        emit('logged_in', flacker, broadcast=True)
    except Exception as e:
        print(f"Error in get_flacker: {e}")
        return


@socketio.on('init_room')
def init_room(data):
    # Method to get stored messages and respond with message payload
    # Takes empty object from client side and loads in messages
    channels = data['open_channels']
    if not is_empty(open_channels):
        channels = open_channels
    emit('load_channels', {'open_channels': channels, 'current_flackers': flackers})


@socketio.on('get_messages')
def load_messages(data):
    # Method to get stored messages and respond with message payload
    # Takes empty object from client side and loads in messages
    messages = data['messages']
    channel = data['channel']
    if not is_empty(message_history):
        messages = message_history
    emit('load_messages', {'messages': messages, 'channel': channel})


@socketio.on('Send message')
def send_message(data):
    # Method to send message to channel
    # Takes message object from client side and adds server timestamp
    try:
        channel = data.get('channel', '')
        body = data.get('body', '')
        sender_sid = data.get('sender_sid', '')
        sender_name = data.get('sender_name', '')
        recipient_name = data.get('recipient_name', '')

        # Validate required fields
        if not all([channel, body, sender_sid, sender_name]):
            return

        # Sanitize input - prevent XSS by escaping HTML
        from markupsafe import escape
        body = str(escape(body))
        sender_name = str(escape(sender_name))

        # Generate fresh timestamp for this message
        timestamp = get_timestamp()

        # Save message
        message = {
            'body'          : body,
            'sender_sid': sender_sid,
            'sender_name': sender_name,
            'timestamp': timestamp,
            'recipient_name': recipient_name,
            'channel': channel
        }

        # check if channel is in message_history
        if channel in message_history:
            # save message
            message_history[channel].append(message)
            # only keep the last MAX_MESSAGES_PER_CHANNEL messages for each channel
            if len(message_history[channel]) >= MAX_MESSAGES_PER_CHANNEL:
                del message_history[channel][0]
        else:
            # add new channel then save message
            message_history[channel] = []
            message_history[channel].append(message)

        # emit the response
        emit('Display message', message, room=channel, broadcast=True)
    except Exception as e:
        print(f"Error in send_message: {e}")
        return


@socketio.on('get_recipient_sid')
def get_sid(data):
    # Method to start private messages
    try:
        recipient_name = data.get('recipient_name', '')
        sender_name = data.get('sender_name', '')
        sender_sid = data.get('sender_sid', '')

        if not all([recipient_name, sender_name, sender_sid]):
            return

        # Check if recipient exists
        if recipient_name not in flackers:
            print(f"Recipient {recipient_name} not found")
            return

        recipient_sid = flackers[recipient_name]['flacker_sid']

        emit('start_private_message', {
            'recipient_name': recipient_name,
            'recipient_sid' : recipient_sid,
            'sender_name'   : sender_name,
            'sender_sid'    : sender_sid
        })
    except Exception as e:
        print(f"Error in get_sid: {e}")
        return


@socketio.on('Private message')
def private_message(data):
    # Method to send Private message to user
    try:
        # extract the payload content
        recipient_sid = data.get('recipient_sid', '')
        recipient_name = data.get('recipient_name', '')
        body = data.get('body', '')
        sender_sid = data.get('sender_sid', '')
        sender_name = data.get('sender_name', '')

        # Validate required fields
        if not all([recipient_sid, recipient_name, body, sender_sid, sender_name]):
            return

        # Check if recipient exists
        if recipient_name not in flackers:
            print(f"Recipient {recipient_name} not found")
            return

        # Sanitize input - prevent XSS by escaping HTML
        from markupsafe import escape
        body = str(escape(body))
        sender_name = str(escape(sender_name))
        recipient_name = str(escape(recipient_name))

        # Generate fresh timestamp for this message
        timestamp = get_timestamp()

        room = flackers[recipient_name]['flacker_sid']
        join_room(room)

        # Save message
        message = {
            'body'          : body,
            'sender_sid': sender_sid,
            'sender_name': sender_name,
            'timestamp': timestamp,
            'recipient_name': recipient_name,
            'recipient_sid': recipient_sid
        }
        emit('Display private message', message, room=room, broadcast=True)
    except Exception as e:
        print(f"Error in private_message: {e}")
        return


@socketio.on('Create channel')
def create_channel(data):
    # Method to create new channel
    try:
        channel = data.get('channel', '')
        if not channel:
            return

        # Sanitize channel name
        from markupsafe import escape
        channel = str(escape(channel))

        if channel not in open_channels:
            open_channels.append(channel)
            print('Channel created: ' + channel)
        print('Open channels: ' + str(open_channels))
        emit('Display channel link', {'channel': channel, 'open_channels': open_channels}, broadcast=True)
    except Exception as e:
        print(f"Error in create_channel: {e}")
        return


@socketio.on('Join channel')
def on_join(data):
    # Method to join channel
    try:
        username = data.get('username', '')
        channel = data.get('channel', '')

        if not all([username, channel]):
            return

        # Sanitize inputs
        from markupsafe import escape
        username = str(escape(username))
        channel = str(escape(channel))

        join_room(channel)
        print(username + ' joined ' + channel)
        emit('Room joined', {'username': username, 'channel': channel}, broadcast=True)
    except Exception as e:
        print(f"Error in on_join: {e}")
        return


@socketio.on('Leave channel')
def on_leave(data):
    # Method to leave channel
    try:
        username = data.get('username', '')
        channel = data.get('channel', '')

        if not all([username, channel]):
            return

        # Sanitize inputs
        from markupsafe import escape
        username = str(escape(username))
        channel = str(escape(channel))

        leave_room(channel)
        print(username + ' left ' + channel)
        emit('Room left', {'username': username, 'channel': channel}, broadcast=True)
    except Exception as e:
        print(f"Error in on_leave: {e}")
        return


if __name__ == '__main__':
    socketio.run(app, debug=True)
