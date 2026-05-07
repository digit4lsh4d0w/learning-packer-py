# Packer

Учебный упаковщик скриптов на Python.

Сжимает питоновские скрипты в самовыполняемые однострочники.

## Использование

На входе питоновский файл, на выходе одна строка типа:

```python
exec(__import__("zlib").decompress(__import__("base64").b85decode("..."),-15))
```

Пример использования:

```bash
python main.py pack input.py packed.py
python main.py unpack packed.py unpacked.py
```

## Принцип работы

Упаковщик берет файл `input.py`, пробует кучу методов сжатия (zlib, bz2, lzma, zstd) и
кодировок (base64, base85), выбирает самый маленький результат и записывает в `packed.py`.

## Версия Python

Версия python: `3.14<=`

Версия выбрана из-за добавления алгоритма сжатия `zstd` в Python 3.14.
