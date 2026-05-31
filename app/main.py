import sys
from app import cmd_handler, parser
def main():
    running = True
    while (running):
        sys.stdout.write("$ ")
        commandLine = input()
        args = parser.parse_cmd(commandLine)
        running = cmd_handler.handle_cmd(args)


if __name__ == "__main__":
    main()
