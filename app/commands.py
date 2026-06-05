import os
import subprocess
import sys
from app import trie, completion
from dataclasses import dataclass
import heapq
import readline
import re

commandList = frozenset({
    "exit",
    "echo",
    "type",
    "pwd",
    "cd",
    "complete", 
    "jobs",
    "history",
    "declare"
})

@dataclass
class bgProcess:
    jobNum: int
    id: int
    cmdString: str
    status: str
    process: subprocess.Popen

wordTrie = trie.Trie()
bgCount = 0
bgJobs = [] #list of bgProcess objects representing background jobs
jobNums = [] #min heap of bg job numbers that are available
appended = 0 #num of history entries appened to file
shellVars = {}

def initialize_trie():
    for command in commandList:
        wordTrie.insert(command)

def handle_cmd(args):
    if args[0] in commandList:
        return handle_builtin(args)
    else:
        return handle_exec(args)

def handle_builtin(args):
    global appended
    command = args[0]
    if (command == "exit"):
        histFile = os.getenv("HISTFILE")
        if (histFile and histFile != "/dev/null"): 
            readline.append_history_file(readline.get_current_history_length() - appended, histFile)
        return False
    elif (command == "echo"):
        for i in range(1, len(args)): #print every arg
            print(args[i], end="")
            if (i != len(args) - 1):
                print(" ", end="")
        print("") #newline
    elif (command == "type"):
        if args[1] in commandList:
            print(args[1], "is a shell builtin")
        else:
            for dir in os.environ["PATH"].split(os.pathsep):
                filePath = os.path.join(dir, args[1])
                if (os.path.isfile(filePath) and os.access(filePath, os.X_OK)):
                    print(args[1], "is", filePath)
                    return True
            print(args[1] + ": not found", file=sys.stderr)
    elif (command == "pwd"):
        print(os.getcwd())
    elif (command == "cd"):
        if (args[1] == "~"):
            args[1] = os.environ["HOME"]
        try:
            os.chdir(args[1])
        except FileNotFoundError:
            print("cd:", args[1] + ": No such file or directory", file=sys.stderr)
    elif (command == "complete"):
        if (args[1] == "-p"):
            path = completion.customCmpleters.get(args[2])
            if path is not None:
                print("complete -C", "\'" + path + "\'", args[2])
            else:
                print("complete:", args[2] + ":", "no completion specification", file=sys.stderr)
        elif (args[1] == "-C"):
            completion.customCmpleters[args[3]] = args[2]
        elif (args[1] == "-r"):
            completion.customCmpleters.pop(args[2], None) #remove custom completer for command if it exists
    elif (command == "jobs"):
        handle_jobs()
    elif (command == "history"):
        start = 1
        if (len(args) > 2):
            if (args[1] == "-r"): #append history from file
                readline.read_history_file(args[2])
                return True
            elif (args[1] == "-w"): #write history to file
                readline.write_history_file(args[2])
                return True
            elif (args[1] == "-a"): # append history to file
                readline.append_history_file(readline.get_current_history_length() - appended, args[2])
                appended = readline.get_current_history_length()
                return True
        if (len(args) > 1): # only display last args[1] entries
            start = readline.get_current_history_length() - int(args[1]) + 1
        for i in range(start, readline.get_current_history_length() + 1):
            print("\t" + str(i), readline.get_history_item(i))
    elif (command == "declare"):
        global shellVars
        if (args[1] == "-p"):
            if (args[2] in shellVars):
                print("declare -- ", args[2] + "=\"", shellVars[args[2]], "\"", sep="")
            else:
                print("declare:", args[2] + ":", "not found", file=sys.stderr)
        else:
            key, value = args[1].split("=")
            if (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key) is not None): #check name validity
                shellVars[key] = value
            else:
                print("declare: `", args[1], "': not a valid identifier", sep="")
    else:
        print(command + ": command not found", file=sys.stderr)
    return True

def handle_exec(args):
    try:
        process = subprocess.Popen(args)
        process.wait()
    except FileNotFoundError: # could not find executable
        print(args[0] + ": not found", file=sys.stderr)
    return True

def handle_bg(args):
    global bgCount
    process = None
    if args[0] in commandList:
        process = subprocess.Popen([sys.executable, args[0]] + args[1:])
    else:
        try:
            process = subprocess.Popen(args)
        except FileNotFoundError: # could not find executable
            print(args[0] + ": not found", file=sys.stderr)
    jobNum = None
    if (len(jobNums) > 0):
        jobNum = heapq.heappop(jobNums) #get smallest available job number
    else:
        bgCount += 1
        jobNum = bgCount
    bgJobs.append(bgProcess(jobNum, process.pid, " ".join(args), "Running", process))
    print("[" + str(jobNum) + "]", str(process.pid))

def handle_jobs(showRunning=True):
    global bgJobs
    removeIndices = []
    for i in range(len(bgJobs)):
        job = bgJobs[i]
        status = subprocess.Popen.poll(job.process) #update job status
        if (status is not None):
            job.status = "Done"
            removeIndices.append(i)
            heapq.heappush(jobNums, job.jobNum) #add job number back to available job numbers
        if (not showRunning and job.status == "Running"):
            continue
        print("[" + str(job.jobNum) + "]", end="")
        if (i == len(bgJobs) - 1):
            print("+", end=" ")
        elif (i == len(bgJobs) - 2):
            print("-", end=" ")
        else:
            print(" ", end=" ")
        print(f"{job.status:<24}", job.cmdString, sep="")
    bgJobs = [job for i, job in enumerate(bgJobs) if i not in removeIndices] #remove completed jobs from bgJobs list

def handle_pipe(args):
    commands = []
    startIndex = 0
    for i in range(len(args)):
        if (args[i] == "|"):
            commands.append(args[startIndex:i])
            startIndex = i + 1
    commands.append(args[startIndex:])

    pipeRead = None
    originalOut = os.dup(sys.stdout.fileno())
    processes = []
    for i in range(len(commands)):
        if (i != 0): #set up stdin for current command
            os.dup2(pipeRead, sys.stdin.fileno())
            os.close(pipeRead)
        if (i != len(commands) - 1): # set up stdout for current command
            pipeRead, pipeWrite = os.pipe()
            os.dup2(pipeWrite, sys.stdout.fileno())
            os.close(pipeWrite)
        else: #last command, restore stdout
            os.dup2(originalOut, sys.stdout.fileno())
            os.close(originalOut)
        if (commands[i][0] in commandList):
            handle_builtin(commands[i])
        else:
            try:
                process = subprocess.Popen(commands[i])
                processes.append(process)
            except FileNotFoundError:
                print(commands[i][0] + ": not found", file=sys.stderr)
    for process in processes:
        process.wait()
