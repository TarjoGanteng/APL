import sys
import os

# Ganti 'namaanda' dengan username PythonAnywhere Anda
project_home = '/home/namaanda/invoice-generator'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application
