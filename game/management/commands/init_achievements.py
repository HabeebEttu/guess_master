from django.core.management.base import BaseCommand
from game.achievements import get_or_create_achievements


class Command(BaseCommand):
    help = 'Initialize default achievements in the database'

    def handle(self, *args, **options):
        created_count = get_or_create_achievements()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} new achievements')
        )
