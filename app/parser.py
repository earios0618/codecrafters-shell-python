def parse_cmd(commandLine):
    args = []
    inSingle = False
    inDouble = False
    takeLiteral = False
    arg = ""
    for ch in commandLine:
        if (takeLiteral):
            takeLiteral = False
            if (inDouble and not (ch == '"' or ch == '\\' or ch == '$' or ch == '`' or ch == '\n')):
                arg += '\\'
            arg += ch
        elif (not inDouble and ch == '\''):
            inSingle = not inSingle
        elif (not inSingle and ch == '"'):
            inDouble = not inDouble
        elif (inDouble):
            arg += ch
        elif (inSingle):
            arg += ch
        elif (ch == '\\'):
            takeLiteral = True
        elif (ch == ' '):
            if (len(arg) >= 1):
                args.append(arg)
                arg = ""
        else:
            arg += ch

    if (len(arg) >= 1): 
        args.append(arg)
    return args