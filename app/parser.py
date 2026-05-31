def parse_cmd(commandLine):
    args = []
    inSingle = False
    inDouble = False
    arg = ""
    for ch in commandLine:
        if (ch == '\''):
            inSingle = not inSingle
        elif (inSingle):
            arg += ch
        elif (ch == ' '):
            if (len(arg) >= 1):
                args.append(arg)
                arg = ""
        else:
            arg += ch

    if (len(arg) >= 1): 
        args.append(arg)
    return args