"""
Handler for bitmap commands (SETBIT, GETBIT, BITCOUNT, BITOP).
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


def handle_setbit(command_parts, store, store_lock, is_key_expired, expiry_times, mark_key_dirty, is_propagated):
    """
    Handle the SETBIT command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
        expiry_times: Dictionary tracking expiry times
        mark_key_dirty: Function to mark key as dirty
        is_propagated: Whether this command is from replication
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 4:
        return encode_error("ERR wrong number of arguments for 'setbit' command")
    
    key = command_parts[1]
    
    try:
        offset = int(command_parts[2])
        value = int(command_parts[3])
    except ValueError:
        return encode_error("ERR value is not an integer or out of range")
    
    if offset < 0 or offset > 536870911:
        return encode_error("ERR bit offset is not an integer or out of range")
    
    if value not in (0, 1):
        return encode_error("ERR bit is not an integer or out of range")
    
    with store_lock:
        if is_key_expired(key):
            bitmap_bytes = bytearray()
        else:
            if key in store:
                existing = store[key]
                if isinstance(existing, bytes):
                    bitmap_bytes = bytearray(existing)
                else:
                    return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
            else:
                bitmap_bytes = bytearray()
        
        byte_offset = offset // 8
        bit_offset = 7 - (offset % 8)
        
        if byte_offset >= len(bitmap_bytes):
            bitmap_bytes.extend(bytearray(byte_offset + 1 - len(bitmap_bytes)))
        
        old_byte = bitmap_bytes[byte_offset]
        old_bit = (old_byte >> bit_offset) & 1
        
        if value == 1:
            bitmap_bytes[byte_offset] |= (1 << bit_offset)
        else:
            bitmap_bytes[byte_offset] &= ~(1 << bit_offset)
        
        store[key] = bytes(bitmap_bytes)
        expiry_times.pop(key, None)
    
    if not is_propagated:
        mark_key_dirty(key)
    
    return encode_integer(old_bit)


def handle_getbit(command_parts, store, store_lock, is_key_expired):
    """
    Handle the GETBIT command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 3:
        return encode_error("ERR wrong number of arguments for 'getbit' command")
    
    key = command_parts[1]
    
    try:
        offset = int(command_parts[2])
    except ValueError:
        return encode_error("ERR value is not an integer or out of range")
    
    if offset < 0 or offset > 536870911:
        return encode_error("ERR bit offset is not an integer or out of range")
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_integer(0)
        
        existing = store[key]
        if isinstance(existing, bytes):
            bitmap_bytes = bytearray(existing)
        elif isinstance(existing, str):
            bitmap_bytes = bytearray(existing.encode("utf-8"))
        else:
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        byte_offset = offset // 8
        bit_offset = 7 - (offset % 8)
        
        if byte_offset >= len(bitmap_bytes):
            return encode_integer(0)
        
        byte_val = bitmap_bytes[byte_offset]
        bit_val = (byte_val >> bit_offset) & 1
        
        return encode_integer(bit_val)


def handle_bitcount(command_parts, store, store_lock, is_key_expired):
    """
    Handle the BITCOUNT command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 2:
        return encode_error("ERR wrong number of arguments for 'bitcount' command")
    
    key = command_parts[1]
    start = None
    end = None
    
    if len(command_parts) >= 4:
        try:
            start = int(command_parts[2])
            end = int(command_parts[3])
        except ValueError:
            return encode_error("ERR value is not an integer or out of range")
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_integer(0)
        
        existing = store[key]
        if isinstance(existing, bytes):
            bitmap_bytes = bytearray(existing)
        else:
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        if start is None:
            bytes_to_count = bitmap_bytes
        else:
            length = len(bitmap_bytes)
            if start < 0:
                start = max(0, length + start)
            if end < 0:
                end = max(0, length + end)
            
            start = max(0, min(start, length))
            end = max(0, min(end, length))
            
            if start > end:
                bytes_to_count = bytearray()
            else:
                bytes_to_count = bitmap_bytes[start:end + 1]
        
        bit_count = 0
        for byte in bytes_to_count:
            while byte:
                byte &= byte - 1
                bit_count += 1
        
        return encode_integer(bit_count)


def handle_bitop(command_parts, store, store_lock, is_key_expired, expiry_times, mark_key_dirty, is_propagated):
    """
    Handle the BITOP command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
        expiry_times: Dictionary tracking expiry times
        mark_key_dirty: Function to mark key as dirty
        is_propagated: Whether this command is from replication
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 4:
        return encode_error("ERR wrong number of arguments for 'bitop' command")
    
    operation = command_parts[1].upper()
    dest_key = command_parts[2]
    source_keys = command_parts[3:]
    
    if operation not in ("AND", "OR", "XOR", "NOT"):
        return encode_error("ERR syntax error")
    
    if operation == "NOT" and len(source_keys) != 1:
        return encode_error("ERR BITOP NOT takes exactly 1 source key")
    elif len(source_keys) < 1:
        return encode_error("ERR at least 1 source key is needed for BITOP")
    
    with store_lock:
        source_bitmaps = []
        max_len = 0
        
        for src_key in source_keys:
            if is_key_expired(src_key) or src_key not in store:
                bitmap_bytes = bytearray()
            else:
                existing = store[src_key]
                if isinstance(existing, bytes):
                    bitmap_bytes = bytearray(existing)
                else:
                    return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
            
            source_bitmaps.append(bitmap_bytes)
            max_len = max(max_len, len(bitmap_bytes))
        
        for i in range(len(source_bitmaps)):
            if len(source_bitmaps[i]) < max_len:
                source_bitmaps[i].extend(bytearray(max_len - len(source_bitmaps[i])))
        
        if operation == "AND":
            result_bitmap = bytearray([0xFF] * max_len) if max_len > 0 else bytearray()
            for src_bitmap in source_bitmaps:
                for i in range(max_len):
                    result_bitmap[i] &= src_bitmap[i]
        elif operation == "OR":
            result_bitmap = bytearray([0x00] * max_len) if max_len > 0 else bytearray()
            for src_bitmap in source_bitmaps:
                for i in range(max_len):
                    result_bitmap[i] |= src_bitmap[i]
        elif operation == "XOR":
            result_bitmap = bytearray([0x00] * max_len) if max_len > 0 else bytearray()
            for src_bitmap in source_bitmaps:
                for i in range(max_len):
                    result_bitmap[i] ^= src_bitmap[i]
        elif operation == "NOT":
            result_bitmap = bytearray()
            if len(source_bitmaps) > 0:
                result_bitmap = bytearray([~byte & 0xFF for byte in source_bitmaps[0]])
        
        store[dest_key] = bytes(result_bitmap)
        expiry_times.pop(dest_key, None)
        
        if not is_propagated:
            mark_key_dirty(dest_key)
        
        return encode_integer(len(result_bitmap))
