"""
Handler for sorted sets commands (ZADD, ZREM, ZCARD, ZRANK, ZRANGE, ZSCORE).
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


def encode_null_bulk_string():
    """Encode a null bulk string as per RESP protocol."""
    return b"$-1\r\n"


def encode_array(elements):
    """Encode a list of strings as a RESP array."""
    if not elements:
        return b"*0\r\n"
    
    response = f"*{len(elements)}\r\n".encode('utf-8')
    for element in elements:
        response += encode_bulk_string(element)
    
    return response


def handle_zadd(command_parts, store, store_lock, is_key_expired, mark_key_dirty, is_propagated):
    """
    Handle the ZADD command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
        mark_key_dirty: Function to mark key as dirty
        is_propagated: Whether this command is from replication
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 4:
        return encode_error("ERR wrong number of arguments for 'zadd' command")
    
    key = command_parts[1]
    i = 2
    nx_xx_flag = None
    ch_flag = False
    
    while i < len(command_parts):
        opt = command_parts[i].upper()
        if opt == "NX":
            nx_xx_flag = "NX"
            i += 1
        elif opt == "XX":
            nx_xx_flag = "XX"
            i += 1
        elif opt == "CH":
            ch_flag = True
            i += 1
        else:
            break
    
    remaining = command_parts[i:]
    if len(remaining) % 2 != 0:
        return encode_error("ERR syntax error")
    
    pairs = []
    for j in range(0, len(remaining), 2):
        try:
            score = float(remaining[j])
            member = remaining[j + 1]
            pairs.append((score, member))
        except ValueError:
            return encode_error("ERR value is not a valid float")
    
    with store_lock:
        if is_key_expired(key):
            store[key] = {}
        
        if key not in store:
            store[key] = {}
        
        zset = store[key]
        
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        added_count = 0
        updated_count = 0
        
        for score, member in pairs:
            member_exists = member in zset
            
            if nx_xx_flag == "NX" and member_exists:
                continue
            elif nx_xx_flag == "XX" and not member_exists:
                continue
            
            if member_exists:
                old_score = zset[member]
                if old_score != score:
                    updated_count += 1
                    zset[member] = score
            else:
                added_count += 1
                zset[member] = score
    
    if not is_propagated:
        mark_key_dirty(key)
    
    if ch_flag:
        return encode_integer(added_count + updated_count)
    else:
        return encode_integer(added_count)


def handle_zrem(command_parts, store, store_lock, is_key_expired, mark_key_dirty, is_propagated):
    """
    Handle the ZREM command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
        mark_key_dirty: Function to mark key as dirty
        is_propagated: Whether this command is from replication
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 3:
        return encode_error("ERR wrong number of arguments for 'zrem' command")
    
    key = command_parts[1]
    members_to_remove = command_parts[2:]
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_integer(0)
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        removed_count = 0
        for member in members_to_remove:
            if member in zset:
                del zset[member]
                removed_count += 1
    
    if not is_propagated:
        mark_key_dirty(key)
    
    return encode_integer(removed_count)


def handle_zcard(command_parts, store, store_lock, is_key_expired):
    """
    Handle the ZCARD command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 2:
        return encode_error("ERR wrong number of arguments for 'zcard' command")
    
    key = command_parts[1]
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_integer(0)
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        return encode_integer(len(zset))


def handle_zrank(command_parts, store, store_lock, is_key_expired):
    """
    Handle the ZRANK command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 3:
        return encode_error("ERR wrong number of arguments for 'zrank' command")
    
    key = command_parts[1]
    member = command_parts[2]
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_null_bulk_string()
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        if member not in zset:
            return encode_null_bulk_string()
        
        members_with_scores = [(score, m) for m, score in zset.items()]
        members_with_scores.sort(key=lambda x: (x[0], x[1]))
        
        for rank, (_, m) in enumerate(members_with_scores):
            if m == member:
                return encode_integer(rank)
        
        return encode_null_bulk_string()


def handle_zrange(command_parts, store, store_lock, is_key_expired):
    """
    Handle the ZRANGE command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 4:
        return encode_error("ERR wrong number of arguments for 'zrange' command")
    
    key = command_parts[1]
    
    try:
        start = int(command_parts[2])
        stop = int(command_parts[3])
    except ValueError:
        return encode_error("ERR value is not an integer or out of range")
    
    withscores = False
    if len(command_parts) > 4 and command_parts[4].upper() == "WITHSCORES":
        withscores = True
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_array([])
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        members_with_scores = [(score, m) for m, score in zset.items()]
        members_with_scores.sort(key=lambda x: (x[0], x[1]))
        
        zset_length = len(members_with_scores)
        start = normalize_index(start, zset_length)
        stop = normalize_index(stop, zset_length)
        
        if start >= zset_length or start > stop:
            return encode_array([])
        
        if stop >= zset_length:
            stop = zset_length - 1
        
        result = []
        for idx in range(start, stop + 1):
            score, member = members_with_scores[idx]
            result.append(member)
            if withscores:
                result.append(str(int(score) if score == int(score) else score))
        
        return encode_array(result)


def handle_zscore(command_parts, store, store_lock, is_key_expired):
    """
    Handle the ZSCORE command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 3:
        return encode_error("ERR wrong number of arguments for 'zscore' command")
    
    key = command_parts[1]
    member = command_parts[2]
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_null_bulk_string()
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        if member not in zset:
            return encode_null_bulk_string()
        
        score = zset[member]
        if score == int(score):
            return encode_bulk_string(str(int(score)))
        else:
            return encode_bulk_string(str(score))


def normalize_index(index, list_length):
    """
    Convert an index (possibly negative) to a positive index.
    """
    if index < 0:
        positive_index = list_length + index
        return 0 if positive_index < 0 else positive_index
    return index
