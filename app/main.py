import sys
from app import commands, parser, completion
import os
import readline

def main():
    running = True
    originalOut = os.dup(sys.stdout.fileno())
    originalIn = os.dup(sys.stdin.fileno())
    originalErr = os.dup(sys.stderr.fileno())
    commands.initialize_trie()
    readline.parse_and_bind("tab: complete")
    readline.set_completer(completion.complete)
    readline.set_completer_delims(" \t\n;")
    histFile = os.getenv("HISTFILE")
    if (histFile and histFile != "/dev/null"): 
        readline.read_history_file(histFile)
        commands.appended = readline.get_current_history_length()
    while (running):
        #restore streams
        os.dup2(originalOut, sys.stdout.fileno())
        os.dup2(originalIn, sys.stdin.fileno())
        os.dup2(originalErr, sys.stderr.fileno())
        commands.handle_jobs(False)
        commandLine = input("$ ")
        args = parser.parse_cmd(commandLine)
        if (args[-1] == "&"): #background job
            args = args[:-1] #remove & from args
            commands.handle_bg(args)
            continue
        elif '|' in args: #pipeline
            commands.handle_pipe(args)
            continue
        running = commands.handle_cmd(args)
    #close dupes
    os.close(originalOut)
    os.close(originalIn)
    os.close(originalErr)

if __name__ == "__main__":
    main()
