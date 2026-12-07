# Диагностики до исправлений

Повторный запуск выполнен после правки отступа в `AccountManager.py`.

| Проверка | Исходный запуск | После правки отступа |
| --- | --- | --- |
| Black | 12 файлов требуют форматирования, 1 не разобран | 13 файлов требуют форматирования |
| Flake8 | 56 замечаний, включая `E999` | 84 замечания |
| Сложность | 4 замечания `CCR001` | 4 замечания `CCR001` |
| Pyrefly | 39 ошибок, 1 предупреждение | 18 ошибок, 1 предупреждение |
| Vulture | 38 замечаний, 1 файл не разобран | 34 замечания |
| Bandit | 12 замечаний, 1 файл пропущен | 16 замечаний |
| pytest | Сбор прерван с `IndentationError` | — |

## Фрагменты вывода

```text
src/ru/hse/client/AccountManager.py:117:75: E999 IndentationError: unindent does not match any outer indentation level
src/ru/hse/Account.py:15:13: F821 undefined name 'random'

src/ru/hse/Account.py:25:5: CCR001 Cognitive complexity is too high (11 > 7)
src/ru/hse/Account.py:49:5: CCR001 Cognitive complexity is too high (8 > 7)
src/ru/hse/Account.py:69:5: CCR001 Cognitive complexity is too high (9 > 7)
src/ru/hse/OperationResponse.py:56:5: CCR001 Cognitive complexity is too high (8 > 7)

ERROR Expected a callable, got `str` [not-callable]
ERROR Cannot index into `Collection[OperationException]` [bad-index]
WARN Cannot find type stubs for module `requests` [untyped-import]

src/ru/hse/Account.py:60: unreachable code after 'return' (100% confidence)
src/ru/hse/OperationResponse.py:70: unsatisfiable 'if' condition (100% confidence)
>> Issue: [B113:request_without_timeout] Call to requests without timeout
>> Issue: [B501:request_with_no_cert_validation] Call to requests with verify=False disabling SSL certificate checks, security issue.
```

[Полный исходный вывод](console-logs.zip)
