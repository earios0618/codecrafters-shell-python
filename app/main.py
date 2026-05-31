import sys


def main():
    running = True
    while (running):
        sys.stdout.write("$ ")
        command = input()
        running = handle_cmd(command)

def handle_cmd(command):
    if (command == "exit"):
        return False
    else:
        print(command + ": command not found")
        return True


if __name__ == "__main__":
    main()
