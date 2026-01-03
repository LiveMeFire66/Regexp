import re
import csv
from collections import defaultdict

# Читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)


# Функция для исправления структуры ФИО
def fix_name_parts(record):
    # Объединяем первые три элемента (Фамилия, Имя, Отчество) и разбиваем по пробелам
    full_name_parts = ' '.join(record[:3]).split(' ')
    # Заполняем исправленные фамилию, имя, отчество; остальные поля оставляем как есть
    fixed_parts = full_name_parts[:3] + [''] * (3 - len(full_name_parts))
    return fixed_parts[:3] + record[3:]


# Функция для форматирования телефонного номера с помощью регулярных выражений
def format_phone(phone):
    if not phone:
        return ''
    # Убираем все нецифровые символы, кроме возможного добавочного "доб."
    phone = phone.strip()
    # Ищем добавочный номер
    extension_match = re.search(r'доб\.?\s*(\d+)', phone, re.IGNORECASE)
    extension = f" доб.{extension_match.group(1)}" if extension_match else ''

    # Извлекаем основную часть номера (только цифры)
    main_digits = re.sub(r'\D', '', re.split(r'доб\.', phone, flags=re.IGNORECASE)[0])

    # Если номер достаточно длинный (обычно 11 цифр для России, включая код страны 7 или 8)
    if len(main_digits) >= 10:
        # Обрабатываем коды: если номер начинается с '8' или '7', берем последние 10 цифр
        if main_digits.startswith('8') or main_digits.startswith('7'):
            main_digits = main_digits[1:] if len(main_digits) > 10 else main_digits
        # Форматируем основную часть
        formatted_main = f"+7({main_digits[:3]}){main_digits[3:6]}-{main_digits[6:8]}-{main_digits[8:10]}"
        return formatted_main + extension
    else:
        # Если номер не соответствует ожидаемому формату, возвращаем исходный
        return phone


# Обработка данных
# 1. Исправляем ФИО для всех записей, кроме заголовка
header = contacts_list[0]
fixed_contacts = [header] + [fix_name_parts(row) for row in contacts_list[1:]]

# 2. Форматируем телефоны
for contact in fixed_contacts[1:]:
    if len(contact) > 5:  # Проверяем, что есть поле для телефона
        contact[5] = format_phone(contact[5])

# 3. Объединяем дублирующиеся записи
# Используем словарь для группировки по ключу (Фамилия, Имя)
merged_dict = defaultdict(list)
for contact in fixed_contacts[1:]:
    key = (contact[0], contact[1])  # Фамилия, Имя
    merged_dict[key].append(contact)

# Объединяем данные для каждого человека
final_contacts = [header]
for key, records in merged_dict.items():
    # Начинаем с первой записи для этого человека
    merged_record = records[0].copy()
    # Объединяем информацию из всех дубликатов
    for other_record in records[1:]:
        for i in range(len(merged_record)):
            if not merged_record[i] and other_record[i]:
                merged_record[i] = other_record[i]
    final_contacts.append(merged_record)

# Запись результата в новый файл CSV
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(final_contacts)

print("Обработка завершена. Результат сохранен в файл 'phonebook.csv'.")