import logging
from services.logic import process_message

logging.basicConfig(level=logging.INFO)

message = "Что такое Docker?"

print("Первый запрос:")
response1 = process_message(message)
print(response1)

print("\nВторой запрос:")
response2 = process_message(message)
print(response2)

print("\nОтветы совпадают:", response1 == response2)