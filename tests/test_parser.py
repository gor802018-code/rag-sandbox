from src.services.query_parser_service import QueryParser


def test_parser_query():
    parser = QueryParser()
    query = "Хочу двушку до 15 млн в Арбате"
    results = parser.parse(query)

    assert results.rooms == 2
    assert results.max_price == 15000000
    assert "арбат" in results.district.lower()
    print(f"{results.semantic_query = }")
    # Проверяем, что в semantic_query нет цифр
    assert not any(char.isdigit() for char in results.semantic_query)
