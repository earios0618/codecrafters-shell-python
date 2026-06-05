import sys
import os
from app import commands

def parse_cmd(commandLine):
    args = []
    inSingle = False
    inDouble = False
    takeLiteral = False
    arg = ""
    i = 0
    while i < len(commandLine):
        ch = commandLine[i]
        if (takeLiteral):
            takeLiteral = False
            if (inDouble and not (ch == '"' or ch == '\\' or ch == '$' or ch == '`' or ch == '\n')):
                arg += '\\'
            arg += ch
        elif (not inDouble and ch == '\''):
            inSingle = not inSingle
        elif (not inSingle and ch == '"'):
            inDouble = not inDouble
        elif (not inSingle and ch == '\\'):
            takeLiteral = True
        elif (not inSingle and ch == "$"):
            commandLine = parse_var(commandLine, i)
            i -= 1
        elif (not inSingle and not inDouble and ch == ' '):
            if (len(arg) >= 1):
                args.append(arg)
                arg = ""
        else:
            arg += ch
        i += 1

    if (len(arg) >= 1): 
        args.append(arg)

    #handle redirection
    remove = []
    for i in range(0, len(args)):
        if (args[i] == ">" or args[i] == "1>"):
            redirect(sys.stdout.fileno(), args[i + 1], 'w')
            remove.extend([i, i + 1])
        elif (args[i] == "2>"):
            redirect(sys.stderr.fileno(), args[i + 1], 'w')
            remove.extend([i, i + 1])
        elif (args[i] == ">>" or args[i] == "1>>"):
            redirect(sys.stdout.fileno(), args[i + 1], 'a')
            remove.extend([i, i + 1])
        elif (args[i] == "2>>"):
            redirect(sys.stderr.fileno(), args[i + 1], 'a')
            remove.extend([i, i + 1])
    args = [arg for i, arg in enumerate(args) if i not in remove]
    return args

def redirect(changeFD, toPath, mode):
    flags = 0
    if (mode == 'w'):
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    elif (mode == 'a'):
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    elif (mode == 'r'):
        flags = os.O_RDONLY
    tofile = os.open(toPath, flags)
    os.dup2(tofile, changeFD)
    os.close(tofile)

def parse_var(commandLine: str, start):
    nameEnd = None
    nameStart = start + 1
    end = None
    if (commandLine[start + 1] == "{"):
        nameStart += 1
        nameEnd = commandLine.find("}", start + 2)
        end = nameEnd + 1
    else:
        nameEnd = commandLine.find(" ", nameStart)
        end = nameEnd
    varName = commandLine[nameStart:nameEnd] if nameEnd != -1 else commandLine[nameStart:]
    varVal = commands.shellVars.get(varName, "")
    newLine = commandLine[:start] + varVal
    if (end != -1 and end < len(commandLine)):
        newLine += commandLine[end:]
    return newLine