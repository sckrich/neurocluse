import os
import django
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')
django.setup()

MigrationRecorder.Migration.objects.filter(app='admin', name='0001_initial').delete()
print("Broken migration deleted")

migrations = MigrationRecorder.Migration.objects.all()
for mig in migrations:
    print(f"{mig.app} - {mig.name}")