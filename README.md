# PG SQL Code Review

[English](#english) | [Русский](#русский)

---

## English

A static analyzer for PL/pgSQL code migrated from Oracle.
Finds typical migration errors: leftover Oracle syntax, encoding problems,
mismatches between Oracle and PostgreSQL versions of packages.

> **Project status.** This is a working tool written during a real migration
> of a large information system from Oracle to PostgreSQL (several hundred
> packages). The SQL code of the system is the property of the customer and
> is not included in the repository, so the script can only be run as-is on
> a similar directory structure. The repository is published as a code sample:
> regex-based static analysis, encoding handling, typical Oracle → PostgreSQL
> migration errors.

### Real findings examples

- the function `STB_IsResidentStatusВefore` — with a Cyrillic "В" instead of
  a Latin "B" (visually indistinguishable, breaks external calls);
- OEM-866 and UTF-8-BOM files among thousands of UTF-8 files;
- `SELECT ... INTO` without `STRICT` — in Oracle an empty result raises
  NO_DATA_FOUND, in PostgreSQL it silently returns NULL;
- `<seq>.nextval;` — Oracle syntax, PostgreSQL uses `nextval('<seq>')`.

### Requirements

- Python 3.7+
- no external dependencies — standard library only

### Setup

1. Edit `settings.ini`: set `base_dir` — the root directory of the SQL code.
   Other paths can be relative to `base_dir` or absolute.
2. `check_warning = True` enables additional warnings
   (SELECT ... INTO without STRICT) — the scan becomes slower.

### Expected directory structure

```
<base_dir>/
  dbObjects/                 PostgreSQL code: one directory per schema,
    <schema>/function.sql    schema functions and procedures in function.sql
  SOFR_ORA/                  original Oracle code (for package comparison)
  SOFR_SqlProc/              original Oracle code, Loans directory
```

The files `files.txt` and `files_types.txt` (next to the script) contain the
list of Oracle packages and their types — used by the package comparison check.
Format: one entry per line; `files.txt` — package file name
(`RSP_COMMON.pkb`), `files_types.txt` — its type (`PACKAGE`, `PACKAGE_MB`,
`PACKAGE_SEC`). Lines in both files correspond by number.

### Usage

```
python main_code.py
```

Modes:

- **1** — full check, including unadapted global constants;
- **2** — fast check without global constants.

The result is printed to the screen and written to a log file
(the path is set by `log_file` in `settings.ini`).
Exit code 1 — configuration error (settings.ini not found, etc.).

### What is checked

- file encoding: UTF-8 only, no BOM;
- leftover Oracle syntax: `NVL`, `NVL2`, `DECODE`, `ROWNUM`, `SYSDATE`,
  `FROM DUAL`, `SQL%ROWCOUNT`, `DBMS_SCHEDULER`, `NLS_SESSION_PARAMETERS`,
  `<seq>.nextval`;
- `replace` / `to_number` / `to_char` calls with the Oracle parameter set;
- `CHR()` / `INSTR()` without the `glob_func` wrapper;
- function calls without a schema name;
- `PERFORM` instead of `CALL` for procedures;
- `UPDATE` with aliases (in views);
- Liquibase headers in data files;
- unadapted global constants (GetGlobalVariable);
- `SELECT ... INTO` without `STRICT` (warnings, `check_warning` mode);
- comparison of Oracle package function lists with their PostgreSQL versions.

Matches inside `/* */` block comments, `--` comments at the beginning of a
line and string literals are ignored; line numbers in the report correspond
to the original file.

---

## Русский

Статический анализатор PL/pgSQL-кода, мигрированного с Oracle.
Ищет типовые ошибки миграции: остатки Oracle-синтаксиса, проблемы кодировки,
несоответствия между Oracle- и PostgreSQL-версиями пакетов.

> **Статус проекта.** Это рабочий инструмент, написанный в ходе реальной
> миграции большой информационной системы с Oracle на PostgreSQL
> (несколько сотен пакетов). SQL-код системы является собственностью
> заказчика и в репозиторий не входит, поэтому запустить скрипт «как есть»
> можно только на похожей структуре каталогов. Репозиторий публикуется
> как пример кода: статический анализ на регулярных выражениях, работа
> с кодировками, поиск типовых ошибок миграции Oracle → PostgreSQL.

### Примеры реальных находок

- функция `STB_IsResidentStatusВefore` — с кириллической «В» вместо латинской
  (визуально неотличимо, ломает вызовы из внешнего кода);
- файлы в OEM-866 и UTF-8-BOM среди тысяч UTF-8-файлов;
- `SELECT ... INTO` без `STRICT` — в Oracle пустая выборка бросает
  NO_DATA_FOUND, в PostgreSQL молча возвращает NULL;
- `<seq>.nextval;` — Oracle-синтаксис, в PostgreSQL `nextval('<seq>')`.

### Требования

- Python 3.7+
- внешних зависимостей нет — только стандартная библиотека

### Настройка

1. Отредактируйте `settings.ini`: укажите `base_dir` — корень каталога
   с SQL-кодом. Остальные пути можно задавать относительно `base_dir`
   или абсолютными.
2. `check_warning = True` включает дополнительные предупреждения
   (SELECT ... INTO без STRICT) — прогон становится медленнее.

### Структура проверяемого кода

Ожидается структура каталогов вида:

```
<base_dir>/
  dbObjects/                 PostgreSQL-код: по каталогу на схему,
    <schema>/function.sql    функции и процедуры схемы — в function.sql
  SOFR_ORA/                  исходный Oracle-код (для сравнения пакетов)
  SOFR_SqlProc/              исходный Oracle-код, каталог Loans
```

Файлы `files.txt` и `files_types.txt` (лежат рядом со скриптом) содержат список
Oracle-пакетов и их типы — используются проверкой сравнения состава функций.
Формат: одна запись на строку; `files.txt` — имя файла пакета
(`RSP_COMMON.pkb`), `files_types.txt` — его тип (`PACKAGE`, `PACKAGE_MB`,
`PACKAGE_SEC`). Строки в файлах соответствуют друг другу по номерам.

### Запуск

```
python main_code.py
```

Режимы:

- **1** — полная проверка, включая поиск неадаптированных глобальных констант;
- **2** — быстрая проверка без глобальных констант.

Результат выводится на экран и записывается в лог-файл
(путь задаётся параметром `log_file` в `settings.ini`).
Код возврата 1 — ошибка конфигурации (не найден settings.ini и т.п.).

### Что проверяется

- кодировка файлов: только UTF-8, без BOM;
- остатки Oracle-синтаксиса: `NVL`, `NVL2`, `DECODE`, `ROWNUM`, `SYSDATE`,
  `FROM DUAL`, `SQL%ROWCOUNT`, `DBMS_SCHEDULER`, `NLS_SESSION_PARAMETERS`,
  `<seq>.nextval`;
- вызовы `replace` / `to_number` / `to_char` с Oracle-набором параметров;
- `CHR()` / `INSTR()` без обёртки `glob_func`;
- вызовы функций без имени схемы;
- `PERFORM` вместо `CALL` для процедур;
- `UPDATE` с алиасами (в представлениях);
- заголовки Liquibase в файлах данных;
- неадаптированные глобальные константы (GetGlobalVariable);
- `SELECT ... INTO` без `STRICT` (предупреждения, режим `check_warning`);
- сравнение состава функций Oracle-пакетов с их PostgreSQL-версией.

Совпадения внутри блочных комментариев `/* */`, комментариев `--` в начале
строки и строковых литералов игнорируются; номера строк в отчёте соответствуют
исходному файлу.
