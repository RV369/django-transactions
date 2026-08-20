from django.db import models


class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    username = models.CharField(max_length=150)
    email = models.CharField(max_length=254)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.username


class Profile(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    has_processed_transactions = models.BooleanField(default=False)

    class Meta:
        db_table = 'profiles'

    def __str__(self):
        return f'Profile({self.user.username})'


class Transaction(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    status = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transactions'

    def __str__(self):
        return f'Transaction({self.id}, {self.status}, {self.amount})'
