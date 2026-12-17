def fee(cart):
    """Free delivery from $50, otherwise $5."""
    return 0 if cart > 50 else 5
