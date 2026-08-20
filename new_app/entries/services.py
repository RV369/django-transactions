from django.db import transaction as db_transaction

from .models import Transaction, User


def process_user_transactions(user_id: int) -> None:
    """
    Атомарно обновляет все транзакции пользователя в статус 'processed'
    и выставляет флаг в профиле.
    """
    with db_transaction.atomic():
        user = User.objects.select_related('profile').get(id=user_id)
        transactions = Transaction.objects.filter(user_id=user_id)
        for txn in transactions:
            txn.status = 'processed'
            txn.save()
        user.profile.has_processed_transactions = True
        user.profile.save()
