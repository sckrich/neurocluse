import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')

app = Celery('neuroshlyuz')

# КРИТИЧЕСКИ ВАЖНЫЕ НАСТРОЙКИ ДЛЯ DEEPSEEK
app.conf.update(
    # УВЕЛИЧИВАЕМ ТАЙМАУТЫ ДЛЯ ВОРКЕРОВ
    worker_timeout=600,           # 10 минут вместо стандартных 30 секунд
    task_time_limit=600,          # 10 минут максимум на задачу
    task_soft_time_limit=300,     # 5 минут - мягкий лимит
    
    # НАСТРОЙКИ ДЛЯ БОЛЬШИХ ФАЙЛОВ И DEEPSEEK
    worker_max_tasks_per_child=10,     # Перезапуск воркера после 10 задач
    worker_max_memory_per_child=200000, # 200MB лимит памяти
    
    # ПОВТОРНЫЕ ПОПЫТКИ И НАДЕЖНОСТЬ
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')