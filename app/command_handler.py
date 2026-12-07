"""
Handler for the COMMAND command and related documentation/encoding functions.
"""

COMMAND_DOCS = {
    # Connection & Auth
    "PING": {
        "summary": "Return the PONG reply.",
        "since": "1.0.0",
        "group": "connection",
        "complexity": "O(1)",
        "arguments": [],
    },
    "ECHO": {
        "summary": "Echo the given string.",
        "since": "1.0.0",
        "group": "connection",
        "complexity": "O(1)",
        "arguments": [
            {"name": "message", "type": "string", "key_spec_index": -1}
        ],
    },
    "AUTH": {
        "summary": "Authenticate the connection.",
        "since": "2.0.0",
        "group": "connection",
        "complexity": "O(N)",
        "arguments": [
            {"name": "username", "type": "string", "optional": True},
            {"name": "password", "type": "string"},
        ],
    },
    "ACL": {
        "summary": "Manage access control list users and rules.",
        "since": "6.0.0",
        "group": "server",
        "complexity": "O(N)",
        "arguments": [
            {"name": "subcommand", "type": "string"},
        ],
    },
    "COMMAND": {
        "summary": "Get array of Redis command details or documentation.",
        "since": "2.8.13",
        "group": "server",
        "complexity": "O(N)",
        "arguments": [
            {"name": "subcommand", "type": "string", "optional": True},
        ],
    },
    # Generic & Strings
    "SET": {
        "summary": "Set the string value of a key (creating it if it does not exist).",
        "since": "1.0.0",
        "group": "string",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "value", "type": "string", "key_spec_index": -1},
            {"name": "ex", "type": "integer", "token": "EX", "optional": True},
            {"name": "px", "type": "integer", "token": "PX", "optional": True},
        ],
    },
    "GET": {
        "summary": "Get the value of a key.",
        "since": "1.0.0",
        "group": "string",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    "INCR": {
        "summary": "Increment the integer value of a key by one.",
        "since": "1.0.0",
        "group": "string",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    "STRLEN": {
        "summary": "Get the length of the value stored at a key.",
        "since": "2.2.0",
        "group": "string",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    "KEYS": {
        "summary": "Find all keys matching the given pattern.",
        "since": "1.0.0",
        "group": "generic",
        "complexity": "O(N)",
        "arguments": [
            {"name": "pattern", "type": "pattern", "key_spec_index": -1}
        ],
    },
    "TYPE": {
        "summary": "Determine the type stored at key.",
        "since": "1.0.0",
        "group": "generic",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    # Lists
    "RPUSH": {
        "summary": "Append one or more elements to a list.",
        "since": "1.0.0",
        "group": "list",
        "complexity": "O(1) for each element added",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "element", "type": "string", "key_spec_index": -1},
        ],
    },
    "LPUSH": {
        "summary": "Prepend one or more elements to a list.",
        "since": "1.0.0",
        "group": "list",
        "complexity": "O(1) for each element added",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "element", "type": "string", "key_spec_index": -1},
        ],
    },
    "LRANGE": {
        "summary": "Get a range of elements from a list.",
        "since": "1.0.0",
        "group": "list",
        "complexity": "O(S+N)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "start", "type": "integer", "key_spec_index": -1},
            {"name": "stop", "type": "integer", "key_spec_index": -1},
        ],
    },
    "LLEN": {
        "summary": "Get the length of a list.",
        "since": "1.0.0",
        "group": "list",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    "LPOP": {
        "summary": "Remove and get the first elements in a list.",
        "since": "1.0.0",
        "group": "list",
        "complexity": "O(N)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "count", "type": "integer", "optional": True},
        ],
    },
    "BLPOP": {
        "summary": "Remove and get the first element in a list, or block until one is available.",
        "since": "2.0.0",
        "group": "list",
        "complexity": "O(N) where N is the number of provided keys",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "timeout", "type": "double", "key_spec_index": -1},
        ],
    },
    # Sorted Sets
    "ZADD": {
        "summary": "Add one or more members to a sorted set, or update its score if it already exists.",
        "since": "1.2.0",
        "group": "sorted_set",
        "complexity": "O(log(N)) for each item added",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "nx", "type": "pure-token", "token": "NX", "optional": True},
            {"name": "xx", "type": "pure-token", "token": "XX", "optional": True},
            {"name": "ch", "type": "pure-token", "token": "CH", "optional": True},
            {"name": "score", "type": "double", "key_spec_index": -1},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    "ZREM": {
        "summary": "Remove one or more members from a sorted set.",
        "since": "1.2.0",
        "group": "sorted_set",
        "complexity": "O(M*log(N))",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    "ZCARD": {
        "summary": "Get the number of members in a sorted set.",
        "since": "1.2.0",
        "group": "sorted_set",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0}
        ],
    },
    "ZRANK": {
        "summary": "Determine the index of a member in a sorted set.",
        "since": "2.0.0",
        "group": "sorted_set",
        "complexity": "O(log(N))",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    "ZRANGE": {
        "summary": "Return a range of members in a sorted set.",
        "since": "1.2.0",
        "group": "sorted_set",
        "complexity": "O(log(N)+M)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "start", "type": "integer", "key_spec_index": -1},
            {"name": "stop", "type": "integer", "key_spec_index": -1},
            {"name": "withscores", "type": "pure-token", "token": "WITHSCORES", "optional": True},
        ],
    },
    "ZSCORE": {
        "summary": "Get the score associated with the given member in a sorted set.",
        "since": "1.2.0",
        "group": "sorted_set",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    # Geospatial
    "GEOADD": {
        "summary": "Add one or more geospatial items in the geospatial index represented using a sorted set.",
        "since": "3.2.0",
        "group": "geo",
        "complexity": "O(log(N)) for each item added",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "longitude", "type": "double", "key_spec_index": -1},
            {"name": "latitude", "type": "double", "key_spec_index": -1},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    "GEOPOS": {
        "summary": "Return longitude and latitude of members in a geospatial index.",
        "since": "3.2.0",
        "group": "geo",
        "complexity": "O(log(N)) for each item requested",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "member", "type": "string", "key_spec_index": -1},
        ],
    },
    "GEODIST": {
        "summary": "Return the distance between two members in a geospatial index.",
        "since": "3.2.0",
        "group": "geo",
        "complexity": "O(log(N))",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "member1", "type": "string", "key_spec_index": -1},
            {"name": "member2", "type": "string", "key_spec_index": -1},
            {"name": "unit", "type": "string", "optional": True},
        ],
    },
    "GEOSEARCH": {
        "summary": "Query a sorted set representing a geospatial index to fetch members matching a given shape.",
        "since": "6.2.0",
        "group": "geo",
        "complexity": "O(N+log(M))",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "fromlonlat", "type": "pure-token", "token": "FROMLONLAT"},
            {"name": "longitude", "type": "double", "key_spec_index": -1},
            {"name": "latitude", "type": "double", "key_spec_index": -1},
            {"name": "byradius", "type": "pure-token", "token": "BYRADIUS"},
            {"name": "radius", "type": "double", "key_spec_index": -1},
            {"name": "unit", "type": "string", "key_spec_index": -1},
        ],
    },
    # Streams
    "XADD": {
        "summary": "Append an entry to a stream.",
        "since": "5.0.0",
        "group": "stream",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "id", "type": "string", "key_spec_index": -1},
            {"name": "field", "type": "string", "key_spec_index": -1},
            {"name": "value", "type": "string", "key_spec_index": -1},
        ],
    },
    "XRANGE": {
        "summary": "Return a range of entries from a stream.",
        "since": "5.0.0",
        "group": "stream",
        "complexity": "O(N)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "start", "type": "string", "key_spec_index": -1},
            {"name": "end", "type": "string", "key_spec_index": -1},
            {"name": "count", "type": "integer", "token": "COUNT", "optional": True},
        ],
    },
    "XREAD": {
        "summary": "Read entries from one or more streams, optionally blocking.",
        "since": "5.0.0",
        "group": "stream",
        "complexity": "O(NM)",
        "arguments": [
            {"name": "count", "type": "integer", "token": "COUNT", "optional": True},
            {"name": "block", "type": "integer", "token": "BLOCK", "optional": True},
            {"name": "streams", "type": "pure-token", "token": "STREAMS"},
            {"name": "key", "type": "key", "key_spec_index": -1},
            {"name": "id", "type": "string", "key_spec_index": -1},
        ],
    },
    # Bitmaps
    "SETBIT": {
        "summary": "Sets or clears the bit at offset in the string value stored at key.",
        "since": "2.2.0",
        "group": "bitmap",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "offset", "type": "integer", "key_spec_index": -1},
            {"name": "value", "type": "integer", "key_spec_index": -1},
        ],
    },
    "GETBIT": {
        "summary": "Returns the bit value at offset in the string value stored at key.",
        "since": "2.2.0",
        "group": "bitmap",
        "complexity": "O(1)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "offset", "type": "integer", "key_spec_index": -1},
        ],
    },
    "BITCOUNT": {
        "summary": "Count set bits in a string.",
        "since": "2.6.0",
        "group": "bitmap",
        "complexity": "O(N)",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": 0},
            {"name": "start", "type": "integer", "optional": True},
            {"name": "end", "type": "integer", "optional": True},
        ],
    },
    "BITOP": {
        "summary": "Perform bitwise operations between strings.",
        "since": "2.6.0",
        "group": "bitmap",
        "complexity": "O(N)",
        "arguments": [
            {"name": "operation", "type": "string", "key_spec_index": -1},
            {"name": "destkey", "type": "key", "key_spec_index": -1},
            {"name": "key", "type": "key", "key_spec_index": -1},
        ],
    },
    # Transactions, Pub/Sub, Replication & Persistence
    "MULTI": {
        "summary": "Mark the start of a transaction block.",
        "since": "1.2.0",
        "group": "transactions",
        "complexity": "O(1)",
        "arguments": [],
    },
    "EXEC": {
        "summary": "Execute all commands issued after MULTI.",
        "since": "1.2.0",
        "group": "transactions",
        "complexity": "O(N)",
        "arguments": [],
    },
    "DISCARD": {
        "summary": "Discard all commands issued after MULTI.",
        "since": "2.0.0",
        "group": "transactions",
        "complexity": "O(N)",
        "arguments": [],
    },
    "WATCH": {
        "summary": "Watch the given keys to determine execution of the MULTI/EXEC block.",
        "since": "2.2.0",
        "group": "transactions",
        "complexity": "O(1) for every key",
        "arguments": [
            {"name": "key", "type": "key", "key_spec_index": -1},
        ],
    },
    "UNWATCH": {
        "summary": "Forget about all watched keys.",
        "since": "2.2.0",
        "group": "transactions",
        "complexity": "O(1)",
        "arguments": [],
    },
    "SUBSCRIBE": {
        "summary": "Listen for messages published to the given channels.",
        "since": "2.0.0",
        "group": "pubsub",
        "complexity": "O(N)",
        "arguments": [
            {"name": "channel", "type": "string", "key_spec_index": -1},
        ],
    },
    "UNSUBSCRIBE": {
        "summary": "Stop listening for messages posted to the given channels.",
        "since": "2.0.0",
        "group": "pubsub",
        "complexity": "O(N)",
        "arguments": [
            {"name": "channel", "type": "string", "optional": True},
        ],
    },
    "PUBLISH": {
        "summary": "Post a message to a channel.",
        "since": "2.0.0",
        "group": "pubsub",
        "complexity": "O(N+M)",
        "arguments": [
            {"name": "channel", "type": "string", "key_spec_index": -1},
            {"name": "message", "type": "string", "key_spec_index": -1},
        ],
    },
    "CONFIG": {
        "summary": "Get or set server configuration parameters.",
        "since": "2.0.0",
        "group": "server",
        "complexity": "O(N)",
        "arguments": [
            {"name": "subcommand", "type": "string"},
        ],
    },
    "INFO": {
        "summary": "Get information and statistics about the server.",
        "since": "1.0.0",
        "group": "server",
        "complexity": "O(1)",
        "arguments": [],
    },
    "WAIT": {
        "summary": "Wait for the synchronous replication of all previous write commands.",
        "since": "3.0.0",
        "group": "generic",
        "complexity": "O(1)",
        "arguments": [
            {"name": "numreplicas", "type": "integer", "key_spec_index": -1},
            {"name": "timeout", "type": "integer", "key_spec_index": -1},
        ],
    },
    "REPLCONF": {
        "summary": "Configure replication state or acknowledge replication offset.",
        "since": "2.8.0",
        "group": "server",
        "complexity": "O(1)",
        "arguments": [],
    },
    "PSYNC": {
        "summary": "Synchronize a replica with a master server.",
        "since": "2.8.0",
        "group": "server",
        "complexity": "O(1)",
        "arguments": [],
    },
}


def encode_bulk_string(s):
    """Encode a string as a RESP bulk string."""
    if isinstance(s, str):
        s_bytes = s.encode('utf-8')
    elif isinstance(s, bytes):
        s_bytes = s
    else:
        s_bytes = str(s).encode('utf-8')
    
    return f"${len(s_bytes)}\r\n{s_bytes.decode('utf-8')}\r\n".encode('utf-8')


def encode_simple_string(s):
    """Encode a string as a RESP simple string."""
    return f"+{s}\r\n".encode('utf-8')


def encode_array(elements):
    """Encode a list of strings as a RESP array."""
    if not elements:
        return b"*0\r\n"
    
    response = f"*{len(elements)}\r\n".encode('utf-8')
    for element in elements:
        response += encode_bulk_string(element)
    
    return response


def encode_integer(num):
    """Encode an integer as a RESP integer."""
    return f":{num}\r\n".encode('utf-8')


def encode_error(error_message):
    """Encode an error message as a RESP simple error."""
    return f"-{error_message}\r\n".encode('utf-8')


def encode_command_doc_entry(cmd_name, doc):
    """Encode a single [cmd_name, [field, value, ...]] entry in RESP2."""
    fields = []
    if "summary" in doc:
        fields.append(("summary", encode_bulk_string(doc["summary"])))
    if "since" in doc:
        fields.append(("since", encode_bulk_string(doc["since"])))
    if "group" in doc:
        fields.append(("group", encode_bulk_string(doc["group"])))
    if "complexity" in doc:
        fields.append(("complexity", encode_bulk_string(doc["complexity"])))

    args = doc.get("arguments", [])
    encoded_args = f"*{len(args)}\r\n".encode("utf-8")
    for arg in args:
        arg_pairs = [
            ("name", encode_bulk_string(arg["name"])),
            ("type", encode_bulk_string(arg["type"])),
        ]
        if "token" in arg:
            arg_pairs.append(("token", encode_bulk_string(arg["token"])))
        if arg.get("optional"):
            arg_pairs.append(("flags", encode_array(["OPTIONAL"])))
        if "key_spec_index" in arg:
            arg_pairs.append(("key_spec_index", encode_integer(arg["key_spec_index"])))

        encoded_args += f"*{len(arg_pairs) * 2}\r\n".encode("utf-8")
        for k, v in arg_pairs:
            encoded_args += encode_bulk_string(k) + v

    fields.append(("arguments", encoded_args))

    out = b"*2\r\n" + encode_bulk_string(cmd_name)
    out += f"*{len(fields) * 2}\r\n".encode("utf-8")
    for k, v_bytes in fields:
        out += encode_bulk_string(k) + v_bytes
    return out


def encode_command_doc_fields(doc):
  """Encode just the [field, value, ...] array for a single command."""
  fields = []
  if "summary" in doc:
    fields.append(("summary", encode_bulk_string(doc["summary"])))
  if "since" in doc:
    fields.append(("since", encode_bulk_string(doc["since"])))
  if "group" in doc:
    fields.append(("group", encode_bulk_string(doc["group"])))
  if "complexity" in doc:
    fields.append(("complexity", encode_bulk_string(doc["complexity"])))

  args = doc.get("arguments", [])
  encoded_args = f"*{len(args)}\r\n".encode("utf-8")
  for arg in args:
    arg_pairs = [
        ("name", encode_bulk_string(arg["name"])),
        ("type", encode_bulk_string(arg["type"])),
    ]
    if "token" in arg:
      arg_pairs.append(("token", encode_bulk_string(arg["token"])))
    if arg.get("optional"):
      encoded_flags = b"*1\r\n" + encode_simple_string("OPTIONAL")
      arg_pairs.append(("flags", encoded_flags))
    if "key_spec_index" in arg:
      arg_pairs.append(("key_spec_index", encode_integer(arg["key_spec_index"])))

    encoded_args += f"*{len(arg_pairs) * 2}\r\n".encode("utf-8")
    for k, v in arg_pairs:
      encoded_args += encode_bulk_string(k) + v

  fields.append(("arguments", encoded_args))

  out = f"*{len(fields) * 2}\r\n".encode("utf-8")
  for k, v_bytes in fields:
    out += encode_bulk_string(k) + v_bytes
  return out


def encode_command_docs_response(cmd_names):
  """Encode a flat RESP2 array [cmd_name, doc_array, cmd_name, doc_array, ...]."""
  pairs = []
  for raw_name in cmd_names:
    name = raw_name.upper()
    if name in COMMAND_DOCS:
      pairs.append((name, encode_command_doc_fields(COMMAND_DOCS[name])))

  out = f"*{len(pairs) * 2}\r\n".encode("utf-8")
  for name, doc_bytes in pairs:
    out += encode_bulk_string(name)
    out += doc_bytes
  return out


def handle_command(command_parts):
    """
    Handle the COMMAND command and its subcommands.
    
    Returns the RESP-encoded response.
    """
    if len(command_parts) == 1:
        return encode_array(list(COMMAND_DOCS.keys()))

    sub = command_parts[1].upper()
    if sub == "DOCS":
        target_cmds = (
            command_parts[2:]
            if len(command_parts) > 2
            else list(COMMAND_DOCS.keys())
        )
        return encode_command_docs_response(target_cmds)
    elif sub == "COUNT":
        return encode_integer(len(COMMAND_DOCS))
    elif sub == "INFO":
        requested = command_parts[2:]
        out = f"*{len(requested)}\r\n".encode("utf-8")
        for raw_name in requested:
            name = raw_name.upper()
            if name not in COMMAND_DOCS:
                out += b"$-1\r\n"
            else:
                out += b"*6\r\n"
                out += encode_bulk_string(name.lower())
                out += encode_integer(-1)
                out += encode_array([])
                out += encode_integer(0)
                out += encode_integer(0)
                out += encode_integer(0)
        return out
    else:
        print(f"Bad command subcommand {sub} {command_parts}")
        return encode_error("ERR unknown command")
