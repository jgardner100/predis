"""
Handler for geospatial commands (GEOADD, GEOPOS, GEODIST, GEOSEARCH).
"""

import math

# Constants for GEOADD validation
GEOADD_LONGITUDE_MIN = -180.0
GEOADD_LONGITUDE_MAX = 180.0
GEOADD_LATITUDE_MIN = -85.05112878
GEOADD_LATITUDE_MAX = 85.05112878

# Geohashing constants
# WGS84 bounds
GEO_LAT_MIN = -85.05112878
GEO_LAT_MAX = 85.05112878
GEO_LONG_MIN = -180.0
GEO_LONG_MAX = 180.0

# Earth's radius in meters (exact value used by Redis)
EARTH_RADIUS_M = 6372797.560856

GEO_STEP = 26


def _quantize_to_26_bits(value, min_val, max_val):
    normalized = (value - min_val) / (max_val - min_val)
    normalized = max(0.0, min(normalized, 1.0 - 1e-12))
    return int(normalized * (1 << GEO_STEP))


def interleave_bits(lat_bits, lon_bits, bit_precision=GEO_STEP):
    """Interleave lon and lat bits into a (2 * bit_precision)-bit integer."""
    hash_code = 0
    for i in range(bit_precision - 1, -1, -1):
        lon_bit = (lon_bits >> i) & 1
        lat_bit = (lat_bits >> i) & 1
        hash_code = (hash_code << 1) | lon_bit
        hash_code = (hash_code << 1) | lat_bit
    return float(hash_code)


def latitude_to_bits(latitude):
    return _quantize_to_26_bits(latitude, GEO_LAT_MIN, GEO_LAT_MAX)


def longitude_to_bits(longitude):
    return _quantize_to_26_bits(longitude, GEO_LONG_MIN, GEO_LONG_MAX)


def geohash_encode(latitude, longitude):
    """Encode latitude and longitude into Redis's 52-bit geohash score."""
    lat_bits = latitude_to_bits(latitude)
    lon_bits = longitude_to_bits(longitude)
    return interleave_bits(lat_bits, lon_bits, GEO_STEP)


def geohash_decode(score):
    """
    Decode a 52-bit geohash score back to latitude and longitude (cell center).
    """
    hash_code = int(score)

    lat_bits = 0
    lon_bits = 0

    for i in range(GEO_STEP - 1, -1, -1):
        lon_bit = (hash_code >> (2 * i + 1)) & 1
        lon_bits = (lon_bits << 1) | lon_bit

        lat_bit = (hash_code >> (2 * i)) & 1
        lat_bits = (lat_bits << 1) | lat_bit

    lat_normalized = (lat_bits + 0.5) / float(1 << GEO_STEP)
    lon_normalized = (lon_bits + 0.5) / float(1 << GEO_STEP)

    latitude = GEO_LAT_MIN + lat_normalized * (GEO_LAT_MAX - GEO_LAT_MIN)
    longitude = GEO_LONG_MIN + lon_normalized * (GEO_LONG_MAX - GEO_LONG_MIN)

    return latitude, longitude


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points on Earth using the Haversine formula.
    """
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2.0) ** 2
    c = 2.0 * math.asin(math.sqrt(a))
    
    return EARTH_RADIUS_M * c


def convert_distance_unit(distance_meters, unit):
    """
    Convert distance from meters to the specified unit.
    """
    if unit == "m":
        return distance_meters
    elif unit == "km":
        return distance_meters / 1000.0
    elif unit == "ft":
        return distance_meters * 3.28084
    elif unit == "mi":
        return distance_meters / 1609.34
    else:
        return distance_meters


def validate_geoadd_coordinates(longitude, latitude):
    """
    Validate longitude and latitude values for GEOADD command.
    """
    if longitude < GEOADD_LONGITUDE_MIN or longitude > GEOADD_LONGITUDE_MAX:
        return False, "longitude"
    
    if latitude < GEOADD_LATITUDE_MIN or latitude > GEOADD_LATITUDE_MAX:
        return False, "latitude"
    
    return True, None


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


def encode_null_array():
    """Encode a null array as per RESP protocol."""
    return b"*-1\r\n"


def encode_array(elements):
    """Encode a list of strings as a RESP array."""
    if not elements:
        return b"*0\r\n"
    
    response = f"*{len(elements)}\r\n".encode('utf-8')
    for element in elements:
        response += encode_bulk_string(element)
    
    return response


def handle_geoadd(command_parts, store, store_lock, is_key_expired, mark_key_dirty, is_propagated):
    """
    Handle the GEOADD command.
    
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
    if len(command_parts) < 5:
        return encode_error("ERR wrong number of arguments for 'geoadd' command")
    
    key = command_parts[1]
    args = command_parts[2:]
    if len(args) % 3 != 0:
        return encode_error("ERR syntax error")
    
    locations = []
    for i in range(0, len(args), 3):
        longitude_str = args[i]
        latitude_str = args[i + 1]
        member = args[i + 2]
        
        try:
            longitude = float(longitude_str)
            latitude = float(latitude_str)
        except ValueError:
            return encode_error("ERR valid longitude,latitude expected")
        
        is_valid, _ = validate_geoadd_coordinates(longitude, latitude)
        if not is_valid:
            return encode_error(f"ERR invalid longitude,latitude pair {longitude},{latitude}")
        
        geohash_score = geohash_encode(latitude, longitude)
        locations.append((member, geohash_score))
    
    with store_lock:
        if is_key_expired(key):
            store[key] = {}
        
        if key not in store:
            store[key] = {}
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        added_count = 0
        for member, geohash_score in locations:
            if member not in zset:
                added_count += 1
            zset[member] = geohash_score
    
    if not is_propagated:
        mark_key_dirty(key)
    
    return encode_integer(added_count)


def handle_geopos(command_parts, store, store_lock, is_key_expired):
    """
    Handle the GEOPOS command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 3:
        return encode_error("ERR wrong number of arguments for 'geopos' command")
    
    key = command_parts[1]
    members = command_parts[2:]
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            result = b"*" + str(len(members)).encode() + b"\r\n"
            for _ in members:
                result += encode_null_array()
            return result
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        response = b"*" + str(len(members)).encode() + b"\r\n"
        for member in members:
            if member in zset:
                score = zset[member]
                latitude, longitude = geohash_decode(score)
                response += b"*2\r\n"
                response += encode_bulk_string(str(longitude))
                response += encode_bulk_string(str(latitude))
            else:
                response += encode_null_array()
        
        return response


def handle_geodist(command_parts, store, store_lock, is_key_expired):
    """
    Handle the GEODIST command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 4:
        return encode_error("ERR wrong number of arguments for 'geodist' command")
    
    key = command_parts[1]
    member1 = command_parts[2]
    member2 = command_parts[3]
    
    unit = "m"
    if len(command_parts) > 4:
        unit = command_parts[4].lower()
    
    valid_units = {"m", "km", "ft", "mi"}
    if unit not in valid_units:
        return encode_error("ERR unsupported unit provided. please use M, KM, FT, MI")
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_null_bulk_string()
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        if member1 not in zset or member2 not in zset:
            return encode_null_bulk_string()
        
        lat1, lon1 = geohash_decode(zset[member1])
        lat2, lon2 = geohash_decode(zset[member2])
        distance_meters = haversine_distance(lat1, lon1, lat2, lon2)
        distance = convert_distance_unit(distance_meters, unit)
        
        return encode_bulk_string(str(distance))


def handle_geosearch(command_parts, store, store_lock, is_key_expired):
    """
    Handle the GEOSEARCH command.
    
    Args:
        command_parts: List of command arguments
        store: Global store dictionary
        store_lock: Lock for store access
        is_key_expired: Function to check if key is expired
    
    Returns:
        RESP-encoded response
    """
    if len(command_parts) < 8:
        return encode_error("ERR wrong number of arguments for 'geosearch' command")
    
    key = command_parts[1]
    
    if command_parts[2].upper() != "FROMLONLAT":
        return encode_error("ERR syntax error")
    
    try:
        search_lon = float(command_parts[3])
        search_lat = float(command_parts[4])
    except (ValueError, IndexError):
        return encode_error("ERR valid longitude,latitude expected")
    
    if command_parts[5].upper() != "BYRADIUS":
        return encode_error("ERR syntax error")
    
    try:
        radius_value = float(command_parts[6])
        radius_unit = command_parts[7].lower()
    except (ValueError, IndexError):
        return encode_error("ERR syntax error")
    
    valid_units = {"m", "km", "ft", "mi"}
    if radius_unit not in valid_units:
        return encode_error("ERR unsupported unit provided. please use M, KM, FT, MI")
    
    if radius_unit == "m":
        radius_meters = radius_value
    elif radius_unit == "km":
        radius_meters = radius_value * 1000.0
    elif radius_unit == "ft":
        radius_meters = radius_value / 3.28084
    elif radius_unit == "mi":
        radius_meters = radius_value * 1609.34
    
    with store_lock:
        if is_key_expired(key) or key not in store:
            return encode_array([])
        
        zset = store[key]
        if not isinstance(zset, dict):
            return encode_error("WRONGTYPE Operation against a key holding the wrong kind of value")
        
        matching_locations = []
        for member, score in zset.items():
            member_lat, member_lon = geohash_decode(score)
            distance = haversine_distance(search_lat, search_lon, member_lat, member_lon)
            if distance <= radius_meters:
                matching_locations.append(member)
        
        return encode_array(matching_locations)
