from app import commands
prevText = ""
matches = []

def cmplt_builtin(text, state):
    global matches, prevText
    if prevText != text:
        prevText = text
        matches = commands.wordTrie.starts_with(text)
    try:
        return matches[state]
    except IndexError:
        return None