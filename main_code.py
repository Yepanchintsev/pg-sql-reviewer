#-------------------------------------------------------------------------------
# Name:        module1
# Purpose:     code review of PG SQL files migrated from Oracle: finds typical migration errors
#
# Author:      Epanchintsev Vadim
#
# Created:     15.04.2024
# Copyright:   (c) Epanchintsev 2024
#-------------------------------------------------------------------------------

from common_functions import XOR, Extract_function_names, Get_files, Find_lines_memory, Check_into_strict, Create_procedure_list
import os, re
import datetime, configparser, sys

def Insert_error(FName, Err_message, lines = ''):
    """
    function inserts an error to the list
    """
    global Err_List
    DirFileName = os.path.relpath(FName, PREFIX)
    if not Err_message in ('', '\n'):
        Err_message = ' - ' + Err_message
    if lines == '':
        Err_List.append(DirFileName + Err_message)
    else:
        Err_List.append(DirFileName + Err_message + ', lines № ' + lines)

def Insert_warning(FName, warning_message, lines = ''):
    """
    function inserts a warning to the list
    """
    global Warn_List
    DirFileName = os.path.relpath(FName, PREFIX)
    if not warning_message in ('', '\n'):
        warning_message = ' - ' + warning_message
    if lines == '':
        Warn_List.append(DirFileName + warning_message)
    else:
        Warn_List.append(DirFileName + warning_message + ', lines № ' + lines)

def Check_codepage(FName): # (3)
    """
    False - if code page is wrong, otherwise True
    """
    with open(FName, 'rb') as file1:
        content = file1.read()

    # check for UTF-8-BOM
    if content.startswith(b'\xEF\xBB\xBF'):
        Insert_error(FName, 'this is UTF-8-BOM')
        return False

    try:
        content.decode('utf-8')
    except UnicodeDecodeError as e:
        # e.start - first position with incorrect byte
        Line_number = content[:e.start].count(b'\n') + 1
        Insert_error(FName, 'this is not UTF-8', str(Line_number))
        return False
    return True

"""
function finds odd structures and comments
"""
def Compare2Files(FFiles): # (2)
    def Compare_2_Files(name1, name2):
        if not os.path.isfile(name1):
            return # Oracle-file not found - nothing to compare
        list1 = []
        list2 = []

        with open(name1, 'rt', encoding='oem', errors='replace') as file1:
            # find in Oracle-file
            for line in file1:
                line = line.lstrip(' ').replace('\t', '')

    #            print('pos1: ' + str(pos1))
                if line[:8].upper() == 'FUNCTION' or line[:9].upper() == 'PROCEDURE':

                    if line[:8].upper() == 'FUNCTION':
                        line = line[9:].strip()
                    else: # PROCEDURE
                        line = line[10:].strip()
                    pos1 = line.find('(')
                    if pos1 == -1:
                        pos1 = line.find('\r')
                        if pos1 == -1:
                            pos1 = line.find('\n')
                            if pos1 == -1:
                                pos1 = line.find(' ')
                    if pos1 == -1:
                        fName = line
                    else:
                        fName = line[:pos1].strip()
                    list1.append(fName.strip())

        list2 = Extract_function_names(name2)

        # find matches of functions names
        fErrorOracleExists = False
        ora_name = os.path.relpath(name1, PREFIX_LOANS if name1.startswith(PREFIX_LOANS) else PREFIX_ORA)
        for fName1 in dict.fromkeys(list1):
            fFound = False
            for fName2 in list2:
                if fName1.upper() == fName2.upper():
                    fFound = True
                    break
            if not fFound: #  if we find at least one match - do not show message in this case
                if not fErrorOracleExists: #  write title only one time
                    Err_List.append( ora_name + '\n' \
                                   '  List of Oracle functions that are not in PG:\n')
                fErrorOracleExists = True
                Err_List[-1] += fName1 + '\n'
                #print(fName1)

        fErrorPGExists = False
        for fName2 in dict.fromkeys(list2):
            fFound = False
            for fName1 in list1:
                if fName1.upper() == fName2.upper():
                    fFound = True
                    break
            if not fFound:  # if we find at least one match - do not show message in this case
                if not fErrorPGExists: # write title only one time
                    if not fErrorOracleExists: # if file name did not print - print it now
                        Err_List.append( ora_name + '\n')
                    Err_List[-1] += '  List of PG functions that are not in Oracle:\n'

                fErrorPGExists = True
                Err_List[-1] += fName2 + '\n'

    # END Compare_2_Files

    global Err_List
    # do not examine these packages
    Exceptions = ('MMARKCOMMON.PKB', 'QB_BP_UTILS.PKB', 'RSBPARTY.PKB', 'RSI_MMARK_MSFO.PKB', 'RSI_NPTX6CALC.PKB', 'RSI_RSB_ACCLAIM.PKB', \
                'RSI_RSB_REFER.PKB', 'RSI_RSB_SPRSVOX.PKB', 'RSI_RSBCORRACCOUNT.PKB', 'UINTEGRATION.PKB', 'USR_DEF34128.PKB', 'WLD_COMMON.PKB', \
                'RSHB_USER.PKB', 'RSI_NPTXCALC.PKB', 'RSI_RSB_STRING.PKB', 'QB_DWH_EXPORT_DU.PKB' , 'RSB_DLCLBOREP.PKB', 'RSHB_RECONCILIATION.PKB', \
                'RSBPARTYMERGE.PKB', 'RSI_RSB_ACCOUNT.PKB', 'LOANSKERNEL.PKB', 'RSI_PM_TAXPROP.PKB', 'BB_BOPREPRO.PKB', 'PM_RESERVE_PRCRES.PKB', \
                'RSB_PAYMENTS_API.PKB', 'RSI_DLCALENDARS.PKB', 'RSI_RSBOPERATIONDISTAFF.PKB', 'RSI_RSBPARTY.PKB', 'LOANSCONST.PKB', 'WLD_EXPREP.PKB', \
                'IT_EVENT.PKB',  'IT_INTEGRATION.PKB', 'RSB_PMWRTOFF.PKB', 'RSP_COMMON.PKB', 'RSP_WEB.PKB', 'RSP_AUDIT.PKB', 'RSP_SETUP.PKB', \
                'RSP_FORM.PKB', 'RSB_GTIM_CSV.PKB', 'RSB_GTIM_MMVB.PKB', 'RSB_GTIM_SPB.PKB', 'RSI_LOANS_SPVARIABLE.PKB', 'RSI_LOANS_TRFFALG.PKB', \
                'RSB_DERIVATIVES.PKB')
    ind = 0
    for line in FFiles:
        line = line.replace('\n', '')

        # find adapted-file
        if line[-4:].upper() == '.PKB' and \
           line.upper() not in Exceptions and \
           FTypes[ind].replace('\n', '') not in ('TypeBank', 'IndexPaymentsMB', 'IndexPaymentsSec', 'Payments'):

           # Oracle package RSP_SECURITIES is named "rsp_security" in PG
           pg_name = line[:-4]
           if pg_name.upper() == 'RSP_SECURITIES':
               pg_name = 'rsp_security'
           file_PG = os.path.join(PREFIX, pg_name, 'function.sql')

           if not os.path.isfile(file_PG):
               print('File not found: ' + os.path.relpath(file_PG, PREFIX))
               ind += 1
               continue

           # file Oracle-file, first of all at the LOAN-directory
           file_ORA = os.path.join(PREFIX_LOANS, 'Loans', line)
           if not os.path.isfile(file_ORA):
               # if we don't find this file at the LOANS directory - find it at the main directory
               file_type = FTypes[ind].replace('\n', '')
               if file_type == 'PACKAGE':
                   file_ORA = os.path.join(PREFIX_ORA, 'SOFR', 'Packages', line)
               elif file_type == 'PACKAGE_MB':
                   file_ORA = os.path.join(PREFIX_ORA, 'PaymentsMB', 'Packages', line)
               else: # PACKAGE_SEC
                   file_ORA = os.path.join(PREFIX_ORA, 'PaymentsSec', 'Packages', line)
           Compare_2_Files(file_ORA, file_PG) # (2)
        ind += 1

def Check_sysdate(FName): # (24)
    """
    function is looking for sysdate
    """
    DirName = os.path.basename(os.path.dirname(FName))
    if DirName in ('it_broker', 'rsb_gtim_csv', 'rsb_gtim_mmvb', 'rsb_gtim_spb', 'rsb_gtim_vr', 'rsb_test_gt', 'rsi_gt') : # these are exceptions
        return
    lines = Find_lines_memory(FFile, r'\Wsysdate\W')
    if lines != '':
        Insert_error(FName, 'Sysdate found', lines)

def Check_SQL_RowCount(FName): # (25)
    """
    function is looking for SQL%RowCount
    """
    lines = Find_lines_memory(FFile, r'\WSQL\%RowCount\W')
    if lines != '':
        Insert_error(FName, 'SQL%RowCount found', lines)

def Check_nextval(FName): # (27)
    """
    function is looking for <name>.nextval
    """
    lines = Find_lines_memory(FFile, r'\w+\.nextval[\s\t\n]*;')
    if lines != '':
        Insert_error(FName, '<name>.nextval found', lines)

def Check_nvl(FName): # (9)
    """
    function is looking for NVL
    """
    lines = Find_lines_memory(FFile, r'\W+(NVL)[\t\s]*\(')
    if lines != '':
        Insert_error(FName, 'NVL found', lines)

def Check_nvl2(FName): # (15)
    """
    function is looking for NVL2
    """
    lines = Find_lines_memory(FFile, r'\W+(NVL2)[\t\s]*\(')
    if lines != '':
        Insert_error(FName, 'NVL2 found', lines)

def Check_nls_session_parameters(FName): # (16)
    """
    function is looking for nls_session_parameters
    """
    lines = Find_lines_memory(FFile, r'\W+(nls_session_parameters)[\t\s]*')
    if lines != '':
        Insert_error(FName, 'NLS_session_parameters found', lines)

def Check_DBMS_SCHEDULER(FName): # (17)
    """
    function is looking for DBMS_SCHEDULER
    """
    DirFileName = os.path.relpath(FName, PREFIX)
    if DirFileName in (r'rsp_job\function.sql') : # these are exceptions
        return
    lines = Find_lines_memory(FFile, r'(\W+|\.)DBMS_SCHEDULER\.')
    if lines != '':
        Insert_error(FName, 'DBMS_SCHEDULER found', lines)


def Check_rownum(FName): # (14)
    """
    function is looking for "Rownum"
    """
    lines = Find_lines_memory(FFile, r'\W+(Rownum)[\t\s]+')
    if lines != '':
        Insert_error(FName, 'Rownum found', lines)


def Check_decode(FName): # (10)
    """
    function is looking for DECODE
    """
    DirFileName = os.path.basename(os.path.dirname(FName))
    if DirFileName in ('utl_raw', 'glob_func', 'rsp_encode', 'it_rudata', 'rsb_dlregisteria', 'nontrading_orders_utils' ) : # these are exceptions
        return
    lines = Find_lines_memory(FFile, r'[^glob_func\.|\w]decode\W')
    if lines != '':
        Insert_error(FName, 'DECODE found', lines)


def Check_chr(FName): # (6)
    """
    function finds chr() without glob_func
    """
    #print(FName)
    DirFileName = os.path.basename(os.path.dirname(FName))
    if DirFileName in ('UINTEGRATION.sql', 'rsi_rsb_gate', 'glob_func',  'rsp_security') : # these are exceptions
        return
    lines = Find_lines_memory(FFile, r'[^\.]CHR[\s\t\n]*\([0-9]')
    if lines != '':
        Insert_error(FName, 'CHR() without glob_func', lines)

def Check_instr(FName): # (26)
    """
    function finds instr() without glob_func
    """
    lines = Find_lines_memory(FFile, r'[\s\t]+INSTR[\s\t\n]*\(')
    if lines != '':
        Insert_error(FName, 'INSTR() without glob_func', lines)

def Check_from_dual(FName): # (13)
    """
    function is looking for "from dual"
    """
    lines = Find_lines_memory(FFile, r'\Wfrom[\s\t\n]+dual\W')
    if lines != '':
        Insert_error(FName, '"from dual" found', lines)

def Check_param_in_function(FName, Function_name, Param_count, Text_error): # (21) (22) (23)
    """
    function is looking for "Function_name" with only "Param_count" parameters
    """

    DirFileName = os.path.basename(os.path.dirname(FName))
    if Function_name == 'replace' and DirFileName in ('rshb_overstock', 'rshb_rsi_sclimit', 'rshb_sofr', 'wld_ufebs') : # these are exceptions
        return
    if Function_name == 'to_char' and DirFileName in ('rsb_test_gt') : # these are exceptions
        return

    all_lines = Find_lines_memory(FFile, r'[\s\t\n]' + Function_name + r'[\s\t\n]*\(')
    lines = ''
    if all_lines != '':
        rows = all_lines.split(', ')
        for one_line in rows:
            line_number = int(one_line) - 1
            pos = FFile[line_number].lower().find(Function_name)
            if pos == -1: # function name doesn't find on this line - skip it
                continue
            ind = pos + len(Function_name) # position in the string
            open_brackets = 0 # count of open but not close brackets
            count_comma = 0 # count of comma
            inside_quotas = False # if we are inside quotas than we do not count brackets
            bracket_found = False # if we find first open bracket
            while True:
                if ind == len(FFile[line_number]) - 1: # go to the next line
                    line_number += 1
                    ind = 0
                    try:
                        while len(FFile[line_number]) <= 1:
                            line_number += 1
                    except:
                        break

                char = FFile[line_number][ind]
                inside_quotas = XOR(inside_quotas, char == "'")
                bracket_found = bracket_found or char == '('
                if inside_quotas:
                    ind += 1
                    continue
                open_brackets += int(char == '(') - int(char == ')')
                count_comma += int(open_brackets == 1 and char == ',')
                # add comma only if we have one open bracket
                # for example, in this case we add comma: replace( t_text,
                # in this example - not: replace(to_char(t_text,
                if count_comma == Param_count - 1 and open_brackets == 0 and bracket_found:
                    lines += one_line + ', '
                    break
                if count_comma >= Param_count:
                    break
                ind += 1

    if lines != '':
        Insert_error(FName, Text_error, lines[: len(lines) - 2])

def Warning_into(FName): # (29)
    """
    function is looking for SELECT INTO (without STRICT)
    generally it is not a mistake, it is a warning;
    but in most cases it might be an error
    """
    lines = Check_into_strict(FName, FFile)

    if lines != []:
        Insert_warning(FName, 'SELECT ... INTO found', ', '.join(lines))

def Check_update_with_alias(FName): # (8)
    """
    function is looking for UPDATE with aliases
    """
    DirFileName = os.path.relpath(FName, PREFIX)
    if  DirFileName[:4] != 'view':
        return
    lines = Find_lines_memory(FFile, r'(update)[\s\t\n]+\w+[\s\t\n]+(\w+)[\s\t\n]+set+[\s\t\n]+[\(]?\2\.')
    if lines != '':
        Insert_error(FName, 'UPDATE with alias', lines)

def Check_functions_without_schemas(FName): # (7)
    """
    function is looking for names of functions without their schemas
    """
    #print(FName)
    DirFileName = os.path.basename(os.path.dirname(FName))
    if DirFileName in ('glob_func', 'utl_raw', 'rsb_gtim_mmvb', 'rsb_gtim_spb', 'rsb_gtim_vr'): # these are exceptions
        return

    list2 = Extract_function_names(FName)
    for Func_name in dict.fromkeys(list2): # remove duplicates (overloaded functions are declared several times)
        # then there is a loop for all files
        # we try to find one function's name
        if DirFileName == 'rsb_balance' and Func_name == 'ROUND': # these are exceptions
            continue
        lines = Find_lines_memory(FFile, r'[^\.\$\w]' + Func_name + r'[\s]*[(]|\A' + Func_name + r'[\s]*[(]')
                          # DirFileName in ('rsb_gtim_mmvb', 'rsb_gtim_spb', 'rsb_gtim_vr'))
        if lines != '':
            Insert_error(FName, Func_name + ' without schema', lines)

def Create_const_list():
    global constants, const_types, const_packages # for common constants (GetGlobalVariable)
    global pack_constants, pack_const_packages    # for package constants
    """
    create lists of constants and their types
    """
    def Convert_type(package, const_name, const_type):
        if const_type[:3] == 'RAW':
            return ''
        f_type = const_type.replace('(', '_').replace(')', '_').replace(',', '_')
        return "GetGlobalVariable_" + f_type.title() + "('" + package + "', '" + const_name + "')"

    flist = Get_files(PATH_INSERTDATA) + Get_files(PATH_INSERTDATA_MB) + Get_files(PATH_INSERTDATA_SEC)
    numb = 0
    # loop for common constants
    for one_file in flist:
        if os.path.split(one_file)[1].lower().replace('_data.sql', '') in FILES_CONST_EXCEPTIONS:
            continue
        with open(one_file, 'rt', encoding = 'utf8') as file1:
            F_content = file1.readlines()
            FirstRow = True
            for line in F_content:
                if line[:4] == "  ('":
                    array = line[4:].split("', '")
                    if FirstRow:
                        # write package name
                        const_packages.append(array[0])
                        FirstRow = False
                        if numb != 0:
                            constants.insert  (numb, []) # insert new row to the Constnats list
                            const_types.insert(numb, []) # insert new row to the Constnats list
                    constants[numb].append(array[0] + r'\.' + array[1])
                    const_types[numb].append(Convert_type(array[0], array[1], array[2]))
        numb += 1

    # loop for package constants
    numb = 0
    for one_file in flist:
        if not os.path.split(one_file)[1].lower().replace('_data.sql', '') in FILES_CONST_EXCEPTIONS:
            continue
        with open(one_file, 'rt', encoding = 'utf8') as file1:
            F_content = file1.readlines()
            FirstRow = True
            for line in F_content:
                if line[:4] == "  ('":
                    array = line[4:].split("', '")
                    if FirstRow:
                        # write package name
                        pack_const_packages.append(array[0])
                        FirstRow = False
                        if numb != 0:
                            pack_constants.insert(numb, []) # insert new row to the Constnats list
                    pack_constants[numb].append(array[0] + "." + array[1])
        numb += 1

def Check_global_var(FName): # (18)
    """
    function is lookng for unadapted global constants, for instance "IT_LOG.C_MSG_TYPE__ERROR"
    it might be getGlobalVariable_VARCHAR_5_('IT_LOG', 'C_MSG_TYPE__ERROR')
    """
    global const_types, constants, const_packages

    # loop for common constants

    for p_ind in range(len(const_packages)):
        lines = Find_lines_memory(FFile, r"\W" + const_packages[p_ind] + r"\.")
        if lines == '':
            continue # that means that there are no global constants for that package and there is no reason to find each global constant
        for ind in range(len(constants[p_ind])):
            one_const = constants[p_ind][ind]
            if os.path.split(FName)[1] == 'function_trigger.sql' and \
              one_const.replace(r'\.', '.') in ('RSI_DLGR.GR_ERROR_20900', 'RSI_DLGR.GR_ERROR_20901'):
                # these exceptions
                continue
            lines = Find_lines_memory(FFile, one_const + r'\W' )
            if lines != '':
                Insert_error(FName, 'global constant "' + one_const.replace(r'\.', '.') + '" is not adapted, it must be ' + const_types[p_ind][ind], lines)

    # loop for package constants
    for p_ind in range(len(pack_const_packages)):
        lines = Find_lines_memory(FFile, "'" + pack_const_packages[p_ind] + "'")
        if lines == '':
            continue # that means that there are no global constants for that package and there is no reason to find each global constant
        for ind in range(len(pack_constants[p_ind])):
            one_const = pack_constants[p_ind][ind]
            #print(str(ind) + ' - ' + one_const)
            lines = Find_lines_memory(FFile, "'" + one_const.split('.')[0] + r"'[\s\t\n]*\,[\s\t\n]*'" + one_const.split('.')[1] + "'")
            if lines != '':
                Insert_error(FName, 'global constant "' + one_const + '" should look like this, not "GetGlobalVariable" ', lines)


def Skip_file(one_file):
    """
    check - if we need to analyze this file or skip it
    """
    DirName = os.path.basename(os.path.dirname(one_file))
    return os.path.split(one_file)[1] not in ('function.sql', 'function_trigger.sql') and DirName != 'view' or \
           DirName[:4] in ('dbms', 'utl_') or \
           DirName in ('glob_func', 'InsertData')

def Create_proc_list():
    """
    this function create list of procedures
    into global array "Procedures"
    """
    global Procedures
    Procedures = Create_procedure_list(PREFIX)

def Check_procedures(FName): # (19)
    """
    Check calls of procedures, that must be CALL, not PERFORM or nothing
    """
    # then check all function for the wrong calls of these procedures
    for one_proc in Procedures:
        lines = Find_lines_memory(FFile, r'perform[\s\t\n]+' + one_proc.replace('.', r'\.') + r'\W')
        if lines != '':
            Insert_error(FName, '"perform ' + one_proc.replace(r'\.', '.') + '", it must be CALL', lines)

def Check_liquibase_comm(FName): # (20)
    """
    Check for liquibase comments that must be at the begining of the file
    at the directories Data, InsertData
    """
    LINE1 = '--LIQUIBASE FORMATTED SQL'
    LINE2 = r'--CHANGESET\s+AUTHOR:\s*\w+\s+RUNALWAYS:TRUE\s+SPLITSTATEMENTS:FALSE[\s\n]*'

    DirFileName = os.path.basename(os.path.dirname(FName))
    if DirFileName in ('sqlj', 'it_information') : # these are exceptions
        return

    with open(FName, 'rt', encoding='utf8') as File1:
        line = File1.readline().rstrip()
        if line.upper() != LINE1:
            Insert_error(FName, 'There are no liquibase comments', '1')
            return
        line = File1.readline().rstrip()
        if re.search(LINE2, line, re.IGNORECASE) == None:  # second line
            Insert_error(FName, 'There are no liquibase comments', '2')



if __name__ == '__main__':
    # SOFR
    PY_DIR = os.path.dirname(os.path.abspath(__file__))     # directory with this script

    # read settings from file
    config = configparser.ConfigParser(interpolation = None) # interpolation=None: do not treat '%' in paths specially
    ini_file = os.path.join(PY_DIR, 'settings.ini')
    if not os.path.isfile(ini_file):
        print('Settings file not found: ' + ini_file)
        sys.exit(1)
    config.read(ini_file, encoding = 'utf8') # utf8 - paths can contain non-English letters

    def Get_path(key, default):
        # the path can be absolute or relative to base_dir
        p = config['Paths'].get(key, default)
        if not os.path.isabs(p):
            p = os.path.join(BASE_DIR, p)
        return p

    BASE_DIR = config['Paths']['base_dir']
    PREFIX = Get_path('db_objects', 'dbObjects')            # PG code
    PREFIX_ORA = Get_path('oracle_dir', 'SOFR_ORA')         # Oracle code
    PREFIX_LOANS = Get_path('loans_dir', 'SOFR_SqlProc')    # Oracle code (Loans)
    LOG_FILE = Get_path('log_file', 'errors.txt')

    PATH_DBINITIAL = Get_path('db_initial', 'dbInitial')
    PATH_INSERTDATA = os.path.join(PATH_DBINITIAL, 'rshb_sofr', 'InsertData')

    # Payments_MB
    PATH_INSERTDATA_MB = os.path.join(PATH_DBINITIAL, 'rshb_rspaym_mb', 'InsertData')

    # Payments_SEC
    PATH_INSERTDATA_SEC = os.path.join(PATH_DBINITIAL, 'rshb_rspaym_sec', 'InsertData')

    CHECK_WARNING = config['Options'].getboolean('check_warning', False) # check for Warnings or not

    # Exceptions:
    # these files use package constants:
    FILES_CONST_EXCEPTIONS = ('it_q_message', 'it_q_manager', 'it_kafka', 'it_efr', 'it_information')

    Err_List = []
    Warn_List = []
    Procedures = []
    constants = [[]]
    const_types = [[]]
    const_packages = []

    pack_constants = [[]]
    pack_const_packages = []

    with open(os.path.join(PY_DIR, 'files_types.txt'), 'rt', encoding='utf8') as FTypes:
        FTypes = FTypes.readlines()
    with open(os.path.join(PY_DIR, 'files.txt'), 'rt', encoding='utf8') as FileNames:
        FFiles = FileNames.readlines()

    # compare the lengths of these files - they must be equal
    if not (len(FFiles) == len(FTypes)) :
        print('Files must have the same number of rows!')
        sys.exit(1)

    print('What would you like to do?')
    print('1 - Full code review, it will take about 9 minutes;')
    print('2 - Code review without check for global constants, it will take about 3 minutes;')
    Choose = input('please choose 1/2: ')
    date1 = datetime.datetime.now()
    print('Begin ' + str(datetime.datetime.now()))

    Create_proc_list()
    print('Procedures list has been created')
    if Choose == '1':
        Create_const_list()
        print('Global constants list has been created')

    res = Get_files(PREFIX)

    for one_file in res:
        if Skip_file(one_file):
            continue

        s = 'file = ' + one_file + '; errors found: ' + str(len(Err_List))
        if CHECK_WARNING:
            s+= ', warnings found: ' + str(len(Warn_List))
        print(s)

        try:
            with open(one_file, 'rt', encoding = 'utf8') as file2:
                FFile = file2.readlines()
        except:
            with open(one_file, 'rt', encoding = 'oem') as file2:
                FFile = file2.readlines()

        if not Check_codepage(one_file):
            # if file has another codepage we skip futher checks
            continue # (3)
        Check_chr(one_file) # (6)
        Check_functions_without_schemas(one_file) # (7)
        Check_update_with_alias(one_file) # (8)
        Check_nvl(one_file) # (9)
        Check_nvl2(one_file) # (15)
        Check_nls_session_parameters(one_file) # (16)
        Check_decode(one_file) # (10)
        Check_from_dual(one_file) # (13)
        Check_rownum(one_file) # (14)
        Check_DBMS_SCHEDULER(one_file) # (17)
        Check_procedures(one_file) # (19)
        Check_liquibase_comm(one_file) # (20)
        Check_param_in_function(one_file, 'replace',   2, '"replace" with only two parameters') # (21)
        Check_param_in_function(one_file, 'to_number', 1, '"to_number" with only one parameter') # (22)
        Check_param_in_function(one_file, 'to_char',   1, '"to_char" with only one parameter') # (23)
        Check_sysdate(one_file) # (24)
        Check_SQL_RowCount(one_file) # (25)
        Check_instr(one_file) # (26)
        Check_nextval(one_file) # (27)
        #Check_ChangeLog
        if CHECK_WARNING:
            Warning_into(one_file) # (29)

        if Choose == '1':
            Check_global_var(one_file) # (18)
    print('-------------')

    #Compare2Files(FFiles) # (2)

    def Print_and_write(string):
        global file2
        """
        print string on the screen and write the same string to the file
        """
        print(string)
        file2.write(string + '\n')

    with open(LOG_FILE, 'wt') as file2:
        if Err_List == []:
            Print_and_write('There are no errors')
        else:
            Err_List.sort() # sort this list by FileNames
            # write errors into the file
            Print_and_write('Errors:')
            for string in Err_List:
                Print_and_write(string)

        if CHECK_WARNING:
            if Warn_List == []:
                Print_and_write('There are no warnings')
            else:
                Warn_List.sort() # sort this list by FileNames
                # write warnings into the file
                Print_and_write('Warnings:')
                for string in Warn_List:
                    Print_and_write(string)

        Print_and_write('End ' + str(datetime.datetime.now()))
        Print_and_write('elapsed time: ' + str(datetime.datetime.now() - date1))
        Print_and_write('Mistakes found: ' + str(len(Err_List)))
        if CHECK_WARNING:
            Print_and_write('Warnings found: ' + str(len(Warn_List)))

    print('Log-file with errors has been created: ' + LOG_FILE)
    input()
