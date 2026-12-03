## Лабораторна робота №2 — Python Security Lab

# Номер варіанта: 15

# Зміст

- [Структура](#структура)
- [Встановлення](#втановлення)
- [Запуск](#запуск)
- [Перевірка](#перевірка)
- [GIT](#git)
- [Автор](#автор)

## Структура

labs/lab03/
- `analysis.py` — перевірка відповіді, вибір Primary CVSS v3.1 і формування звіту.
- `api_client.py` — HTTP-заголовки та GET-запит до NVD CVE API 2.0.
- `main.py` — CLI, локальне читання JSON і виведення звіту.
- `data/nvd_sample.json` — синтетичний файл для запуску без мережі.
- `tests/` — тести аналізу, HTTP-клієнта та CLI.

## Встановлення
Команди виконувати з кореня репозиторію в активованому віртуальному середовищі:

```powershell
python -m pip install requests pytest ruff
```

## Запуск
Локальний режим (без HTTP-запиту):

```powershell
python -m labs.lab04.main --cve CVE-2099-10001 --input labs/lab04/data/nvd_sample.json
```

Режим NVD API (один ручний запит):

```powershell
python -m labs.lab04.main --cve CVE-2021-44228
```

## Перевірка

```powershell
python -m pytest labs/lab04/tests -q
ruff check labs/lab04
ruff format --check labs/lab04
```

## Git

```powershell
git status
git add .
git commit -m "update7
git push
```

# Автор

- Автор: [Volodya](https://github.com/jem228)