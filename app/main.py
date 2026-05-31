import sys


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
    else:
        print(command + ": command not found")
        return True


if __name__ == "__main__":
    main()
