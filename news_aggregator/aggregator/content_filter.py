BANNED_WORDS = ['abuse', 'violence', 'hate', 'adult']

def is_content_safe(text):
    for word in BANNED_WORDS:
        if word.lower() in text.lower():
            return False
    return True
