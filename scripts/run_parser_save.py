from src.services.ingestion_service import IngestionService

if __name__ == "__main__":
    print("Запуск парсера...")
    service = IngestionService()
    print(f'Кол-во сохраненных квартир: {service.run(query="квартира")}')
    print("Парсинг завершен.")
