from app import commands
prevText = ""
matches = []

def cmplt_builtin(text, state):
    global matches, prevText
    if prevText != text:
        prevText = text
        matches = commands.wordTrie.starts_with(text)
        for i in range(len(matches)):
            matches[i] = matches[i] + " " #add trailing space
    try:
        return matches[state]
    except IndexError:
        return None