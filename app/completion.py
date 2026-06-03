from importlib.resources import path
import os
import readline
import subprocess
from app import commands

matches = []
customCmpleters = {}

def cmplt_builtin(text):
    global matches
    matches = commands.wordTrie.starts_with(text)
    for i in range(len(matches)):
        matches[i] = matches[i] + " " #add trailing space

def complete(text, state):
    global matches
    if state == 0: #first time for this text, generate matches
        matches = [] #clear previous matches
        tokens = readline.get_line_buffer().split()
        path = customCmpleters.get(tokens[0])
        if path is not None: #custom completer specified for command
            process = subprocess.Popen([path, text], stdout=subprocess.PIPE)
            output, _ = process.communicate()
            matches = output.decode().splitlines()
            for i in range(len(matches)):
                matches[i] += " " #add trailing space for files
        elif (readline.get_begidx() == 0 or (len(tokens) == 2 and tokens[0] == "type")):
            cmplt_builtin(text)
            cmplt_exec(text)
        else:
            cmplt_file(text) 
    return matches[state] if state < len(matches) else None

def cmplt_file(text):
    global matches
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

def cmplt_exec(text):
    global matches
    for dir in os.environ["PATH"].split(os.pathsep): #check every dir in PATH for matches
        try:
            for file in os.listdir(dir):
                if file.startswith(text) and os.access(os.path.join(dir, file), os.X_OK):
                    matches.append(file + " ") #add trailing space
        except FileNotFoundError:
            continue
            
            
            