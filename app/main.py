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
    
    while (running):
        commandLine = input("$ ")
        args = parser.parse_cmd(commandLine)
        running = commands.handle_cmd(args)
        #restore streams
        os.dup2(originalOut, sys.stdout.fileno())
        os.dup2(originalIn, sys.stdin.fileno())
        os.dup2(originalErr, sys.stderr.fileno())
    #close dupes
    os.close(originalOut)
    os.close(originalIn)
    os.close(originalErr)

if __name__ == "__main__":
    main()
