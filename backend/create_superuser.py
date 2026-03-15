#!/usr/bin/env python
"""Create a Django superuser if it doesn't exist and environment variables are set."""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Get credentials from environment variables
username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')

# Check if all required environment variables are set
if not username or not password:
    print('[INFO] Superuser creation skipped: DJANGO_SUPERUSER_USERNAME and/or DJANGO_SUPERUSER_PASSWORD not set.')
    print('[INFO] To create a superuser automatically, set the following environment variables:')
    print('[INFO]   - DJANGO_SUPERUSER_USERNAME')
    print('[INFO]   - DJANGO_SUPERUSER_PASSWORD')
    print('[INFO]   - DJANGO_SUPERUSER_EMAIL (optional)')
else:
    # Use default email if not provided
    if not email:
        email = ''
    
    # Check if superuser already exists
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f'[SUCCESS] Superuser "{username}" created successfully.')
    else:
        print(f'[INFO] Superuser "{username}" already exists.')
