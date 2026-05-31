import sys
import os
import subprocess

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
    if args[0] in commands:
        return handle_builtin(args)
    else:
        return handle_exec(args)

def handle_builtin(args):
    command = args[0]
    if (command == "exit"):
        return False
    elif (command == "echo"):
        for i in range(1, len(args)): #print every arg
            print(args[i], end="")
            if (i != len(args)):
                print(" ", end="")
        print("") #newline
    elif (command == "type"):
        if args[1] in commands:
            print(args[1], "is a shell builtin")
        else:
            for dir in os.environ["PATH"].split(os.pathsep):
                filePath = os.path.join(dir, args[1])
                if (os.path.isfile(filePath) and os.access(filePath, os.X_OK)):
                    print(args[1], "is", filePath)
                    return True
            print(args[1] + ": not found")
    else:
        print(command + ": command not found")
    return True

def handle_exec(args):
    for dir in os.environ["PATH"].split(os.pathsep):
        filePath = os.path.join(dir, args[0])
        if (os.path.isfile(filePath) and os.access(filePath, os.X_OK)):
            args[0] = filePath
            process = subprocess.Popen(args)
            process.wait()
            return True
    print(args[0] + ": not found") # could not find executable
    return True
if __name__ == "__main__":
    main()
