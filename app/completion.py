import os
import readline

from app import commands
prevText = None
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
        matches = []
        cmplt_builtin(text)
        cmplt_exec(text)
    return matches[state] if state < len(matches) else None

def complete(text, state):
    global prevText
    tokens = readline.get_line_buffer().split()
    if (readline.get_begidx() == 0 or (len(tokens) == 2 and tokens[0] == "type")):
        return cmplt_cmd(text, state)
    else:
        return cmplt_file(text, state) 

def cmplt_file(text, state):
    global matches, prevText
    if prevText != text:
        prevText = text
        matches = []
        dir = '.' #default to current dir
        beginText = ""
        if '/' in text:
            dir = os.path.dirname(text)
            beginText = dir + "/"
            text = os.path.basename(text)
        try:
            for file in os.listdir(dir):
                if file.startswith(text):
                    trailingChar = " " if os.path.isfile(os.path.join(dir, file)) else "/"
                    matches.append(beginText + file + trailingChar) #add trailing space for files and / for dirs
        except FileNotFoundError:
            pass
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
            
            
            