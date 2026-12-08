from src.services.query_parser_service import QueryParser

parser = QueryParser()
result = parser.parse("двушку до 60 млн в Москве")
print(result)
