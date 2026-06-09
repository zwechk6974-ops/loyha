from django.core.management.base import BaseCommand
from django.conf import settings
from accounts.models import CustomUser
import os


def get_env(key, default=None):
    """settings.py dagi env() funksiyasiga murojaat qilmasdan to'g'ridan .env o'qish"""
    env_path = settings.BASE_DIR / '.env'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, _, v = line.partition('=')
                    if k.strip() == key:
                        return v.strip()
    return os.environ.get(key, default)


class Command(BaseCommand):
    help = 'Super admin yaratish'

    def handle(self, *args, **options):
        username = get_env('ADMIN_USERNAME', 'admin007')
        password = get_env('ADMIN_PASSWORD', 'admin007')

        if not CustomUser.objects.filter(username=username).exists():
            CustomUser.objects.create_superuser(
                username=username,
                password=password,
                user_type='admin',
                first_name='Super',
                last_name='Admin',
            )
            self.stdout.write(self.style.SUCCESS("Super admin muvaffaqiyatli yaratildi!"))
            self.stdout.write(f"Login: {username}")
            self.stdout.write(f"Parol: {password}")
        else:
            self.stdout.write(self.style.WARNING("Super admin allaqachon mavjud!"))
