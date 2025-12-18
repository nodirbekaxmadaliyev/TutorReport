from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils.text import slugify
from django.core.validators import MinLengthValidator, MaxLengthValidator

class CustomUserManager(UserManager):
    def create_user(self, username=None, email=None, password=None, **extra_fields):
        if not password and not extra_fields.get("is_superuser", False):
            password = "12345678"
        return super().create_user(username=username, email=email, password=password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not password:
            raise ValueError("Superuser uchun password majburiy.")
        return super().create_superuser(username=username, email=email, password=password, **extra_fields)

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        TUTOR = "tutor", "Tutor"
        COMMISSION = "commission", "Komissiya"

    first_name = models.CharField(max_length=150, blank=False)
    last_name = models.CharField(max_length=150, blank=False)
    middle_name = models.CharField(max_length=150, blank=True)

    role = models.CharField(max_length=20, choices=Role.choices, blank=False)
    image = models.ImageField(upload_to="users/", blank=False, null=False)
    phone = models.CharField(
        max_length=13,
        validators=[MinLengthValidator(13), MaxLengthValidator(13)],
    )
    objects = CustomUserManager()

    def _build_username(self) -> str:
        fn = slugify(self.first_name) or "user"
        ln = slugify(self.last_name) or "user"
        return f"{fn}.{ln}.{self.id}"

    def save(self, *args, **kwargs):
        creating = self._state.adding

        if creating and not self.is_superuser and not self.password:
            self.set_password("12345678")

        super().save(*args, **kwargs)

        if not self.is_superuser and (not self.username or self.username.strip() == ""):
            new_username = self._build_username()
            if self.username != new_username:
                self.username = new_username
                super().save(update_fields=["username"])

    def delete(self, using=None, keep_parents=False):
        """
        User o‘chirilganda rasm faylini ham o‘chiradi
        """
        if self.image:
            self.image.delete(save=False)

        return super().delete(using=using, keep_parents=keep_parents)
