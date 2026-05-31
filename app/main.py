import sys
from app import cmd_handler, parser
import os

def main():
    running = True
    originalOut = os.dup(sys.stdout.fileno())
    originalIn = os.dup(sys.stdin.fileno())
    originalErr = os.dup(sys.stderr.fileno())
    while (running):
        sys.stdout.write("$ ")
        commandLine = input()
        args = parser.parse_cmd(commandLine)
        running = cmd_handler.handle_cmd(args)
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
