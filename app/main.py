import sys

commands = frozenset({
    "exit",
    "echo",
    "type"
})

def main():
    running = True
    while (running):
        sys.stdout.write("$ ")
        commandLine = input()
        args = commandLine.split()
        running = handle_cmd(args)

def handle_cmd(args):
    command = args[0]
    if (command == "exit"):
        return False
    elif (command == "echo"):
        for i in range(1, len(args)): #print every arg
            print(args[i], end="")
            if (i != len(args)):
                print(" ", end="")
        print("") #newline
        return True
    elif (command == "type"):
        if args[1] in commands:
            print(args[1], "is a shell builtin")
        else:
            print(args[1], ": not found")
    else:
        print(command, ": command not found")
        return True


if __name__ == "__main__":
    main()
