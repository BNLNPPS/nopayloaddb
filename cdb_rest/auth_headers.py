def parse_bearer_token(header):
    """Return the token from a two-part Bearer header."""
    parts = header.split()
    if len(parts) != 2 or parts[0] != 'Bearer':
        raise ValueError('Wrong access_token format')
    return parts[1]
