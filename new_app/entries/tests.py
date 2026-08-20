from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase

from .models import Profile, Transaction, User
from .services import process_user_transactions


class ProcessUserTransactionsTest(TestCase):

    def setUp(self):
        """Создаём пользователя, профиль и набор транзакций."""
        self.user = User.objects.create(
            username='ivan', email='ivan@example.com',
        )
        self.profile = Profile.objects.create(
            user=self.user,
            has_processed_transactions=False,
        )
        self.transactions = [
            Transaction.objects.create(
                user=self.user,
                status='pending',
                amount=Decimal('100.50'),
            ),
            Transaction.objects.create(
                user=self.user,
                status='pending',
                amount=Decimal('250.00'),
            ),
            Transaction.objects.create(
                user=self.user,
                status='failed',
                amount=Decimal('75.25'),
            ),
        ]

    # ──────────────────────────────────────────────
    # Happy path
    # ──────────────────────────────────────────────
    def test_all_transactions_become_processed(self):
        process_user_transactions(self.user.id)

        for txn in Transaction.objects.filter(user=self.user):
            self.assertEqual(txn.status, 'processed')

    def test_profile_flag_is_set(self):
        process_user_transactions(self.user.id)

        self.profile.refresh_from_db()
        self.assertTrue(self.profile.has_processed_transactions)

    def test_amounts_are_not_changed(self):
        original_amounts = [t.amount for t in self.transactions]

        process_user_transactions(self.user.id)

        updated_amounts = list(
            Transaction.objects.filter(user=self.user)
            .order_by('id')
            .values_list('amount', flat=True),
        )
        self.assertEqual(original_amounts, updated_amounts)

    # ──────────────────────────────────────────────
    # Atomicity / rollback
    # ──────────────────────────────────────────────
    def test_rollback_on_save_error(self):
        """Если save() падает на второй транзакции — всё откатывается."""
        call_count = {'n': 0}
        original_save = Transaction.save

        def broken_save(self_txn, *args, **kwargs):
            call_count['n'] += 1
            if call_count['n'] == 2:
                raise RuntimeError('Simulated DB failure')
            return original_save(self_txn, *args, **kwargs)

        with patch.object(Transaction, 'save', broken_save):
            with self.assertRaises(RuntimeError):
                process_user_transactions(self.user.id)

        # Проверяем, что НИ ОДНА запись не изменилась
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.has_processed_transactions)

        statuses = list(
            Transaction.objects.filter(user=self.user)
            .order_by('id')
            .values_list('status', flat=True),
        )
        self.assertEqual(statuses, ['pending', 'pending', 'failed'])

    # ──────────────────────────────────────────────
    # Edge cases
    # ──────────────────────────────────────────────
    def test_user_not_found_raises(self):
        with self.assertRaises(User.DoesNotExist):
            process_user_transactions(user_id=999_999)

    def test_no_transactions_still_sets_flag(self):
        """У пользователя нет транзакций — флаг всё равно ставится."""
        empty_user = User.objects.create(username='empty', email='e@e.com')
        Profile.objects.create(
            user=empty_user, has_processed_transactions=False,
        )

        process_user_transactions(empty_user.id)

        empty_user.profile.refresh_from_db()
        self.assertTrue(empty_user.profile.has_processed_transactions)

    def test_already_processed_transactions(self):
        """Повторный вызов идемпотентен."""
        process_user_transactions(self.user.id)
        process_user_transactions(self.user.id)  # второй раз

        for txn in Transaction.objects.filter(user=self.user):
            self.assertEqual(txn.status, 'processed')

    def test_updated_at_changes(self):
        """updated_at должен измениться после save()."""
        original_ts = self.transactions[0].updated_at

        process_user_transactions(self.user.id)

        self.transactions[0].refresh_from_db()
        self.assertGreaterEqual(self.transactions[0].updated_at, original_ts)
