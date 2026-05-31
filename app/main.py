import sys

running = True

def main():
    while (running):
        sys.stdout.write("$ ")
        command = input()
        handle_cmd(command)

def handle_cmd(command):
    if (command == "exit"):
        running = False
    else:
        print(command + ": command not found")


if __name__ == "__main__":
    main()
