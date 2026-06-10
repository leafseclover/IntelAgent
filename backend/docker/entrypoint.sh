#!/bin/bash
set -e

# Run database migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Create system roles if not exist
echo "Initializing system data..."
python manage.py shell << 'EOF'
from apps.users.models import Role, Permission
from django.contrib.auth.models import Permission as AuthPermission
from django.contrib.contenttypes.models import ContentType

admin_role, _ = Role.objects.get_or_create(name="admin", defaults={"description": "系统管理员", "is_system": True})
analyst_role, _ = Role.objects.get_or_create(name="analyst", defaults={"description": "安全分析师", "is_system": True})
viewer_role, _ = Role.objects.get_or_create(name="viewer", defaults={"description": "只读用户", "is_system": True})

# Create superuser if not exists
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username="admin").exists():
    User.objects.create_superuser("admin", "admin@example.com", "admin123456")
    print("Superuser created: admin / admin123456")
EOF

echo "Starting application..."
exec "$@"
