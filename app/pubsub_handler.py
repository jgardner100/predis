"""
Handler for publish/subscribe commands (SUBSCRIBE, UNSUBSCRIBE, PUBLISH).
"""


def encode_bulk_string(s):
    """Encode a string as a RESP bulk string."""
    if isinstance(s, str):
        s_bytes = s.encode('utf-8')
    elif isinstance(s, bytes):
        s_bytes = s
    else:
        s_bytes = str(s).encode('utf-8')
    
    return f"${len(s_bytes)}\r\n{s_bytes.decode('utf-8')}\r\n".encode('utf-8')


def encode_error(error_message):
    """Encode an error message as a RESP simple error."""
    return f"-{error_message}\r\n".encode('utf-8')


def encode_integer(num):
    """Encode an integer as a RESP integer."""
    return f":{num}\r\n".encode('utf-8')


def encode_array(elements):
    """Encode a list of strings as a RESP array."""
    if not elements:
        return b"*0\r\n"
    
    response = f"*{len(elements)}\r\n".encode('utf-8')
    for element in elements:
        response += encode_bulk_string(element)
    
    return response


def handle_publish(channel_name, message_contents, subscribers, subscribers_lock, 
                   connection_sockets, connection_sockets_lock):
    """
    Handle the PUBLISH command.
    
    Args:
        channel_name: The channel to publish to
        message_contents: The message to publish
        subscribers: Dictionary mapping channels to subscriber connection IDs
        subscribers_lock: Lock for subscribers dictionary
        connection_sockets: Dictionary mapping connection IDs to sockets
        connection_sockets_lock: Lock for connection_sockets dictionary
    
    Returns:
        RESP-encoded integer response with number of subscribers that received the message
    """
    with subscribers_lock:
        if channel_name in subscribers:
            subscriber_count = len(subscribers[channel_name])
        else:
            subscriber_count = 0
    
    deliver_message_to_subscribers(channel_name, message_contents, subscribers, 
                                   subscribers_lock, connection_sockets, connection_sockets_lock)
    return encode_integer(subscriber_count)


def deliver_message_to_subscribers(channel_name, message_contents, subscribers, 
                                  subscribers_lock, connection_sockets, connection_sockets_lock):
    """
    Deliver a published message to all subscribed clients.
    
    Args:
        channel_name: The channel name
        message_contents: The message contents
        subscribers: Dictionary mapping channels to subscriber connection IDs
        subscribers_lock: Lock for subscribers dictionary
        connection_sockets: Dictionary mapping connection IDs to sockets
        connection_sockets_lock: Lock for connection_sockets dictionary
    """
    import socket
    
    message_response = b"*3\r\n"
    message_response += b"$7\r\nmessage\r\n"
    message_response += encode_bulk_string(channel_name)
    message_response += encode_bulk_string(message_contents)
    
    with subscribers_lock:
        if channel_name not in subscribers:
            return
        subscriber_list = list(subscribers[channel_name])
    
    with connection_sockets_lock:
        for conn_id in subscriber_list:
            if conn_id in connection_sockets:
                try:
                    conn_socket = connection_sockets[conn_id]
                    conn_socket.sendall(message_response)
                    print(f"Delivered message to subscriber {conn_id} on channel {channel_name}")
                except (socket.error, BrokenPipeError) as e:
                    print(f"Failed to deliver message to subscriber {conn_id}: {e}")
