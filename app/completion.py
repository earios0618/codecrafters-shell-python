import os

from app import commands
prevText = ""
matches = []

def cmplt_builtin(text):
    global matches
    matches = commands.wordTrie.starts_with(text)
    for i in range(len(matches)):
        matches[i] = matches[i] + " " #add trailing space
    
def cmplt_cmd(text, state):
    global matches, prevText
    if prevText != text:
        prevText = text
        cmplt_builtin(text)
        cmplt_exec(text)
    return matches[state] if state < len(matches) else None


def cmplt_exec(text):
    global matches
    for dir in os.environ["PATH"].split(os.pathsep): #check every dir in PATH for matches
        try:
            for file in os.listdir(dir):
                if file.startswith(text) and os.access(os.path.join(dir, file), os.X_OK):
                    matches.append(file + " ") #add trailing space
        except FileNotFoundError:
            continue
            
            
            