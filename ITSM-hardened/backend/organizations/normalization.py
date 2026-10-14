import unicodedata


def normalize_direction_name(value):
    """Stable key shared by SQLite and PostgreSQL, independent of collation."""
    decomposed = unicodedata.normalize('NFKD', unicodedata.normalize('NFKC', value).casefold())
    return ' '.join(''.join(char for char in decomposed if not unicodedata.combining(char)).split())
