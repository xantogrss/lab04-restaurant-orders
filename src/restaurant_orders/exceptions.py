class RestaurantError(Exception):
    """Базовий виняток доменної області ресторану."""


class DomainValidationError(RestaurantError):
    """Помилка валідації даних сутності (некоректна ціна, кількість тощо)."""


class DishNotFoundError(RestaurantError):
    """Страву не знайдено в меню або репозиторії."""


class OrderNotFoundError(RestaurantError):
    """Замовлення не знайдено."""


class EmptyOrderError(RestaurantError):
    """Операція неможлива для порожнього замовлення."""


class PaymentFailedError(RestaurantError):
    """Помилка під час проведення оплати."""