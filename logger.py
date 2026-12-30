
def newLine():
    print('\n', end='')

def error(string):
    print(f'[\033[31mError\033[0m]: {string}', end='')

def info(string):
    print(f'[\033[32mInfo\033[0m]:  {string}', end='')

def warn(string):
    print(f'[\033[33mWarn\033[0m]:  {string}', end='')

def counter(string, index, n):
    percent = 100.0 * (index + 1) / (n)
    info(f'{string:20} {index+1}/{n} ({percent:.0f}%)            \r')
    if (index + 1) == n:
        newLine()

