from src.ingestion.filters import RuleBasedFilter


class MockItem:
    def __init__(self, title, url, price):
        self.title = title
        self.url = url
        self.price = price


def test_filter_valid_apartment():
    item = MockItem(
        title="2-к. квартира, 72,8 м²",
        url="https://www.avito.ru/moskva/kvartiry/123",
        price="15 000 000",
    )
    assert RuleBasedFilter.validate(item) is True


def test_filter_rejects_services():
    item = MockItem(
        title="Уничтожение тараканов",
        url="https://www.avito.ru/moskva/predlozheniya_uslug/123",
        price="500",
    )
    assert RuleBasedFilter.validate(item) is False
