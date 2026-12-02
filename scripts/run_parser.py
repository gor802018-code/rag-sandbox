from avito_sdk import AvitoClient

# Инициализируем клиент (пока без прокси)
client = AvitoClient()

print("Ищу квартиры в Москве...")
try:
    # Ищем квартиры (пока просто попробуем получить хоть что-то)
    # Внимание: параметры могут отличаться, смотри документацию SDK
    results = client.search(
        query="квартира",
        region="moskva",
        limit=5,  # Возьмем только 5 штук для теста
    )

    for item in results:
        print(f"Найдено: {item.title} | Цена: {item.price} | URL: {item.url}")

except Exception as e:
    print(f"Ошибка: {e}")
