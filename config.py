import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_DIR = os.path.join(BASE_DIR, 'inputs')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')

SADTALKER_DIR = os.path.join(BASE_DIR, 'sadtalker')
LATENTSYNC_DIR = os.path.join(BASE_DIR, 'LatentSync')

SYSTEM_PYTHON = r'C:\Users\deejo\AppData\Local\Programs\Python\Python310\python.exe'

SADTALKER_PYTHON = os.path.join(BASE_DIR, 'sadtalker_env', 'Scripts', 'python.exe')
LATENTSYNC_PYTHON = os.path.join(BASE_DIR, 'latentsync_env', 'Scripts', 'python.exe')

def get_sadtalker_python():
    if os.path.exists(SADTALKER_PYTHON):
        return SADTALKER_PYTHON
    return SYSTEM_PYTHON

def get_latentsync_python():
    if os.path.exists(LATENTSYNC_PYTHON):
        return LATENTSYNC_PYTHON
    return SYSTEM_PYTHON
