from django.core.management.base import BaseCommand
from home.models import Location

class Command(BaseCommand):
    help = 'seeds database with preset campus locations'

    def handle(self, *args, **kwargs):
        locations = [
    {'code':'TL', 'name':'Tully Cafe', 'latitude':42.33445098176401, 'longitude': -71.16913562797124},
    {'code':'CB', 'name':'The Chocolate Bar', 'latitude':42.33430247508045, 'longitude':-71.1712543326758},
    {'code':'RT', 'name':'The Rat', 'latitude':42.3348332749909, 'longitude':-71.17123855309578},
    {'code':'LL', 'name':'Lower Live', 'latitude':42.338111793023224, 'longitude':-71.16782851337717},
    {'code':'EN', 'name':"Eagle's Nest", 'latitude':42.33346219457678, 'longitude':-71.17145809442847},
    {'code':'MC', 'name':'McElroy Commons', 'latitude':42.33326812631404, 'longitude':-71.17242290476533},
    {'code':'HS', 'name':'Hillside Cafe', 'latitude':42.33630030658416, 'longitude':-71.16838300049551},
    {'code':'ST', 'name':'Stuart Dining Hall', 'latitude':42.34191678036806, 'longitude':-71.19392436801918},
    ]

        for loc in locations:
            obj, created = Location.objects.update_or_create(
                code=loc['code'],
                defaults={
                    'name': loc['name'],
                    'latitude': loc['latitude'],
                    'longitude': loc['longitude'],
                }
            )
        self.stdout.write(self.style.SUCCESS('locations seeded successfully'))
