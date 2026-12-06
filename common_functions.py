#-------------------------------------------------------------------------------
# Name:        common functions
# Purpose:     in this file there some functions that are used in another files
#
# Author:      Epanchintsev
#
# Created:     23.05.2024
# Copyright:   (c) Epanchintsev 2024
#-------------------------------------------------------------------------------

import os, re

"""
this is just XOR, there is no such function among build-in functions
"""
XOR = lambda A, B: (not(A and B)) and (not(not A and not B))

"""
put qoutas at the both sides of the string
"""
qq = lambda str1: "'" + str1 + "'"

def GetType(Path, str_type):
    """
    function define scalar type of table
    - Path - directory with tables definitions, files in this directory can have table name as its name
          for example bik_swif_dbf.sql for table "bik_swif_dbf"
          inside file each field is placed in own line
    - str_type - string with certain type of table, for example "tt_information.mail_group%type"
    """
    Table_name = str_type.split('.')[0]
    Table_field = str_type.split('.')[1].lower().replace('%type','')

    file_name = os.path.join(Path, Table_name) + '.sql'
    try:
        with open(file_name, 'rt', encoding='utf-8') as file_:
            content = file_.readlines()
    except:
        try:
            with open(file_name, 'rt', encoding='windows-1251') as file_:
                content = file_.readlines()
        except:
            return ''

    for line in content:
        match = re.search(r'\W*' + Table_field + r'[\s\t]', line, re.IGNORECASE)
        if match is not None:
            s = line[match.end() : ].strip()
            # end of line might be 'DEFAULT', end of line or last comma
            # type numeric(32,12) contains comma inside, so we need to find last comma
            match = re.search(r'\WDEFAULT\W', s, re.IGNORECASE)
            if match is not None:
                pos = match.start()
            else:
                match = re.search(r',$', s, re.IGNORECASE)
                if match is not None:
                    pos = match.start()
                else:
                    pos = len(s)
            Field_type = (s[: pos].replace('NOT NULL', '').strip())
            return Field_type
        return ''

def Compare_dirs(dir1, dir2, indexes = False):
    """
    this function compares all files in two directories
    """
    def LoadFile(FileName):
        try:
            with open(FileName, 'rt', encoding='utf-8') as file_:
                content = file_.readlines()
        except:
            try:
                with open(FileName, 'rt', encoding='windows-1251') as file_:
                    content = file_.readlines()
            except:
                return []

        # then remove all leading and traling spases and convert to lower case
        ind = 0
        while ind < len(content):
            content[ind] = content[ind].strip().lower()
            ind += 1
        return content

    Files1 = Get_files(dir1)
    ind = 0
    while ind < len(Files1):
        # write only file names
        Files1[ind] = os.path.split(Files1[ind])[1]
        ind += 1

    Files2 = Get_files(dir2)
    ind = 0
    while ind < len(Files2):
        # write only file names
        Files2[ind] = os.path.split(Files2[ind])[1]
        ind += 1

    for one_file in Files1:
        if one_file in Files2:
            content1 = LoadFile(os.path.join(dir1, one_file))
            content2 = LoadFile(os.path.join(dir2, one_file))

            # delete all empty strings from the end of the file
            while content1 and content1[-1].strip().replace('\t', '').replace('\n', '') == '':
                content1.pop()

            while content2 and content2[-1].strip().replace('\t', '').replace('\n', '') == '':
                content2.pop()

            # if we compare indexes we compare only two rows and ignore "
            if not indexes and content1 != content2 or \
               indexes and (content1[0] != content2[0] and content1[1].replace('"', '').replace(';', '') != content2[1].replace('"', '').replace(';', '')):
                print(one_file + ' not matches to another')

        else:
            print(one_file + ' has been deleted')

    for one_file in Files2:
        if not one_file in Files1:
            print(one_file + ' has been added')

def Get_files_only(dir_path, extentions, WithSubDir = True):
    """
    function returns list of files in directory
    dir_path: full path to directory
    extention: list of file extensions which will be included in a result
    WithSubDir: if True - include sub directories
    including subdirectories;
    function is recursive
    """
    res = []
    # het file list
    files = os.listdir(dir_path)

    for one_file in files:
        if os.path.isfile(os.path.join(dir_path, one_file)):
            if (one_file[-3:] in extentions):
                res.append(os.path.join(dir_path, one_file))
        elif WithSubDir: # this is directory
             res += Get_files_only(os.path.join(dir_path, one_file), extentions, WithSubDir) # recursive call with subdirectory
    return res

def Get_files(dir_path, not_extention = None, WithSubDir = True):
    """
    function returns list of files in directory
    dir_path: full path to directory
    not_extention: list of file extensions which will not be included in a result
    WithSubDir: if True - include sub directories
    including subdirectories;
    function is recursive
    """
    if not_extention is None:
        not_extention = ['xml']
    res = []
    # het file list
    files = os.listdir(dir_path)

    for one_file in files:
        if os.path.isfile(os.path.join(dir_path, one_file)):
            if not (one_file[-3:] in not_extention):
                res.append(os.path.join(dir_path, one_file))
        else: # this is directory
            if WithSubDir and not (one_file in ('.svn', 'constraint', 'data', 'index', 'operator', 'sequence', 'table', 'type')):
                res += Get_files(os.path.join(dir_path, one_file), not_extention, WithSubDir) # recursive call with subdirectory
    return res

def Get_directories(dir_path):
    """
    function returns set of subdirectories in "dir_path" in lower case
    """
    res = set()
    files = os.listdir(dir_path)

    for one_file in files:
        if not os.path.isfile(os.path.join(dir_path, one_file)):
            res.add(one_file.lower())
    return res

def Get_directories_list(dir_path):
    """
    function returns sorted list of subdirectories in "dir_path" in lower case
    """
    return sorted(Get_directories(dir_path))

def Extract_function_names(FileName):
    """
    Exctract into list all names of functions and procedures in "FileName"
    """
    list2 = []
    with open(FileName, 'rt', encoding='oem', errors='replace') as file2:
        FNames = file2.readlines()
        # join whole file to the one string
        line = ''.join(FNames)
        line = line.replace(' ', '')
        line = line.replace('\n', '').replace('\r', '').replace('\t', '')
        line = line.upper()
        line = line.replace('CREATEORREPLACEPROCEDURE', 'CREATEORREPLACEFUNCTION')
        # find in PG-file
        while True:
            pos1 = line.find('CREATEORREPLACEFUNCTION')
            if pos1 == -1:
                break
            line = line[pos1+23:]
            pos1 = line.find('.')
            pos2 = line.find('(') # that might be a function without schema declaration
            if pos2 < pos1 and pos1 != -1 or \
                pos1 == -1 and pos2 != -1:
                break # do not need functions without schema declaration
            else:
                line = line[pos1 + 1:]
                pos1 = line.find('(')
                fName = line[:pos1]
            if fName.find('|') == -1:
                list2.append(fName)
    return list2

def Find_lines(FileName, regexp, Check_russian_words = False):
    """
    Function opens "FileName" and then is looking for a substring defined in regular expression "regexp";
    returns string with line numbers where these substrings were found
    """
    with open(FileName, 'rt', encoding='oem', errors='replace') as file2:
        FLines = file2.readlines()
    return Find_lines_memory(FLines, regexp, Check_russian_words)

def Find_lines_memory(FLines, regexp, Check_russian_words = False):
    """
    Function has "FLines" and then is looking for substring defined in regular expression "regexp";
    returns string with line numbers where these substrings were found
    Difference with previous function is that we have FLines that contains content from text file
    this function defines if the symbol at iPosition and at the line iLine locates inside
    - multi-comments
    - single comment that started from the begining of the line
    So if single comment starts from the middle of the line this function does not find it
    For instance:
    UPDATE Table -- just a comment CHR
    in this example function does not find that "CHR" locates inside the comment
    if "Check_russian_words" = True then we try to find previous symbol and
    if this symbol is a cyrillic symbol that we ignore this match, we assume that this match is inside the comment string
    """
    def Pos_inside_comment(iLine, iPosition):
        nonlocal FLines
        line_number = 1 # line number in the checked file
        Inside_comments = False # are we inside the multi-comment ?
        for one_line in FLines:
            if line_number == iLine:
                # define the position, it might be inside the comments or quotes
                rest_line = one_line[:iPosition]
                # count comments
                if Inside_comments:
                    Inside_comments2 = not(rest_line.count(r'/*') - rest_line.count(r'*/') == -1)
                else:
                    Inside_comments2 = (rest_line.count(r'/*') - rest_line.count(r'*/') == 1)
                rest_line = rest_line.replace('\t', '').lstrip()
                return Inside_comments2 or rest_line[:2] == '--'

            # count comments and quotes
            if Inside_comments:
                Inside_comments = not(one_line.count(r'/*') - one_line.count(r'*/') == -1)
            else:
                Inside_comments = (one_line.count(r'/*') - one_line.count(r'*/') == 1)
            line_number += 1
        return False
    # END Pos_inside_comment;

    lines = []
    # join whole file to the one string
    whole_str = ''.join(FLines)
    # whole_str is a single string but it contains \n
    # where new lines begin in the text files;
    # so we can count \n to define the line number where "rexexp" was found
    prev_lines = 1
    while True:
        match = re.search(regexp, whole_str, re.IGNORECASE)
        if match is not None:
            start_str = whole_str[:match.start() + 1] # before whole_str[:match.start()]
            found_str = whole_str[match.start() : match.end() - 1]
            if found_str[0] == '\n':
                found_str = found_str[1:]
            # cut the string
            whole_str = whole_str[match.end() - 1:]
            fLine = start_str.count('\n') + prev_lines - 1
            fPosition = match.start() - start_str.rfind('\n') + 1
            prev_lines += start_str.count('\n') + found_str.count('\n')
            # fLine, fPosition - these are coordinates from the text file
            if Check_russian_words and fPosition > 3 and ord(FLines[fLine][fPosition - 3]) >= 9400: # it means russian symbol
                continue
            if not Pos_inside_comment(fLine + 1, fPosition):
                # check - if this text inside string
                line_str = start_str[start_str.rfind('\n') + 1:]
                # - line_str - this is the begining of the string where we found found_str
                if line_str[:fPosition].count("'")%2 == 0: # if the number of quotation marks is an even number
                    lines.append(str(fLine + 1))
                #lines.append(str(start_str.count('\n') + prev_lines))
        else:
            break
    return ', '.join(lines)

# translation table: a symbol read in OEM-866 -> the correct symbol in Windows-1251
# (the text was Windows-1251 but was opened as OEM-866)
OEM_TABLE = str.maketrans({
    '└': 'А', '┴': 'Б', '┬': 'В', '├': 'Г', '─': 'Д', '┼': 'Е', 'и': 'Ё', '╞': 'Ж',
    '╟': 'З', '╚': 'И', '╔': 'Й', '╩': 'К', '╦': 'Л', '╠': 'М', '═': 'Н', '╬': 'О',
    '╧': 'П', '╨': 'Р', '╤': 'С', '╥': 'Т', '╙': 'У', '╘': 'Ф', '╒': 'Х', '╓': 'Ц',
    '╫': 'Ч', '╪': 'Ш', '┘': 'Щ', '┌': 'Ъ', '█': 'Ы', '▄': 'Ь', '▌': 'Э', '▐': 'Ю',
    '▀': 'Я',
    'р': 'а', 'с': 'б', 'т': 'в', 'у': 'г', 'ф': 'д', 'х': 'е', '╕': 'ё', 'ц': 'ж',
    'ч': 'з', 'ш': 'и', 'щ': 'й', 'ъ': 'к', 'ы': 'л', 'ь': 'м', 'э': 'н', 'ю': 'о',
    'я': 'п', 'Ё': 'р', 'ё': 'с', 'Є': 'т', 'є': 'у', 'Ї': 'ф', 'ї': 'х', 'Ў': 'ц',
    'ў': 'ч', '°': 'ш', '∙': 'щ', '·': 'ъ', '√': 'ы', '№': 'ь', '¤': 'э', '■': 'ю',
    '\xa0': 'я', '╣': '№'})

def OEM_to_ASCII(str_OEM):
    return str_OEM.translate(OEM_TABLE)

def Is_OEM866_codepage(FName):
    """
    this function checks codepage OEM-866
    True - if file has OEM-866 codepage
    False - otherwise
    """
    with open(FName, 'rb') as file1:
        content = file1.read()
        # Check for UTF-8-BOM
        if len(content) > 3 and \
           content[0] == 0xEF and content[1] == 0xBB and content[2] == 0xBF:
            # this is UTF-8-BOM
            return False

        for i in range(0, len(content)):
            if not (0x01 <= content[i] <= 0xAF or \
                    0xE0 <= content[i] <= 0xF1 or \
                    content[i] in (0xB3, 0xFC)): # B3 - vertical line, FC - this is symbol №
                return False
    return True

def Check_into_strict(FName, FFile):
    """
    function is looking for SELECT INTO (without STRICT)
    generally it is not a mistake, it is a warning;
    but in most cases it might be an error
    Return lines(list) with these warning
    """
    def Get_line_number(position):
        return original_file[:position].count('/n/r') + 1

    DirName = os.path.basename(os.path.dirname(FName))  # directory name: 'rshb_sofr'
    if DirName == 'glob_func' or \
       DirName[:4] == 'dbms' or \
       DirName == 'rshb_sofr' and os.path.basename(FName) == 'function.sql': # exceptions
        return []

    REPLACE_STR = r'/n/r' # change new lines to these combination of symbols
    whole_file = ''.join(FFile)
    whole_file = whole_file.replace('\n', REPLACE_STR)
    original_file = whole_file # save the original file content
    i = 0
    lines = []
    while True:
        # find main expession
        match = re.search(r"select[\s\t\n" + REPLACE_STR + r"]+.[^;]+\b(?<!--)\bINTO[\s\t\n" + REPLACE_STR + r"]+\b(?![\s\t\n" + REPLACE_STR + r"]*strict)\b", whole_file, re.IGNORECASE  )
        if match is None:
            break
        # check for one-line comment at the string
        if re.search(r'^[\s\t]*--', FFile[Get_line_number(i + match.end()) - 1]) is not None:
            # this is a commented string - skip it
            i += match.end()
            whole_file = whole_file[match.end():]
            continue

        # find constractions like "SELECT 1 FROM ..."
        match_exec = re.search(r"select[\s\t\n" + REPLACE_STR + r"]+\b(?!\binto\b)\w+\b[\s\t\n" + REPLACE_STR + r"]from[\s\t\n" + REPLACE_STR + r"]+", whole_file[match.start():], re.IGNORECASE  )
        if  match_exec is not None and \
            match_exec.start() <= 1:
            i += match.end()
            whole_file = whole_file[match.end():]
            continue

        # Check for construction "execute ' Select...' Into "
        match_exec = re.search(r"execute[\s\t\n" + REPLACE_STR + r"]*'[\s\t\n" + REPLACE_STR + r"]*(select|with)[\s\t\n]+.[^;]+\b(?<!--)\bINTO[\s\t\n" + REPLACE_STR + r"]+\b(?![\s\t\n" + REPLACE_STR + r"]*strict)\b", whole_file, re.IGNORECASE  )
        if match_exec is not None and \
            match_exec.start() < match.start() and \
            match_exec.end() == match.end():
            i += match.end()
            whole_file = whole_file[match.end():]
            continue # if found this "execute" then skip


        # Check for construction " Select...' Into ... from ;"
        match_exec = re.search(r"select[\s\t\n" + REPLACE_STR + r"]+.[^;]+\b(?<!--)\bINTO[\s\t\n" + REPLACE_STR + r"]+.[^;]+\Wfrom[\W" + REPLACE_STR + r"]+", whole_file[match.start():], re.IGNORECASE  )
        if match_exec is None or \
            match_exec is not None and \
            match_exec.start() > 1:
            i += match.end()
            whole_file = whole_file[match.end():]
            continue # if not found this construction then skip

        # check for calling function after FROM:
        # SELECT ... FROM package.some_func(
        s = whole_file[match.start() + match_exec.end():]
        if re.search(r"^[\s\t\n" + REPLACE_STR + r"]*\w+\.\w+[\s\t\n" + REPLACE_STR + r"]*\(", s) is not None:
            i += match.end()
            whole_file = whole_file[match.end():]
            continue # if not found this construction then skip

        #match = re.search(r'select[\s\t\n]+.[^;]+INTO[\s\t\n' + REPLACE_STR + r']+', whole_file, re.IGNORECASE  ) # re.MULTILINE
        str_between = whole_file[match.start() + 6 : match.end()]
        # then find some words between SELECT and INTO
        # perhaps this can be done using regular expressions, but it is too hard
        m2 = re.search(r'(insert[\s\t\n]+|sum[\s\t\n]*\(|count[\s\t\n]*\(|min[\s\t\n]*\(|max[\s\t\n]*\(|public\.pgv_|nextval[\s\t\n]*\(|returning[\s\t\n]+|merge[\s\t\n]+|array_agg[\s\t\n]+)', str_between, re.IGNORECASE)
        # if we find these words - skip this line
        i += match.end()
        whole_file = whole_file[match.end():]
        if m2 is not None:
            continue
        lines.append(str(Get_line_number(i)))
    return lines

def Create_procedure_list(Path):
    """
    this function creates list of procedures
    and returns array "Procedures"
    """
    #global Procedures

    flist = Get_files(Path)
    ind = 0
    while ind < len(flist):
        DirName = os.path.basename(os.path.dirname(flist[ind]))
        if os.path.split(flist[ind])[1] not in ('function.sql', 'function_trigger.sql') or \
            DirName  == 'glob_func' or \
            DirName[:4] in ('dbms', 'utl_'):
           flist.pop(ind)
        else:
            ind += 1

    Procedures = [] # list of all procedures
    for one_file in flist:
        try:
            with open(one_file, 'rt', encoding = 'utf8') as file1:
                FLines = file1.readlines()
        except:
            with open(one_file, 'rt', encoding = 'oem') as file1:
                FLines = file1.readlines()

        F_content = ''.join(FLines) # one file in one string

        matches = re.findall(r'replace[\s\t\n]+procedure[\s\t\n]+\w+\.\w+', F_content, re.IGNORECASE)
        for s in matches:
            ProcName = re.sub(r'replace[\s\t\n]+procedure[\s\t\n]+', '', s, 1, re.IGNORECASE)
            Procedures.append(ProcName)
    return Procedures
