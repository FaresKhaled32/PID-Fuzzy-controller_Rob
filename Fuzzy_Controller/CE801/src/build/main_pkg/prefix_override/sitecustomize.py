import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/mdrive/fa26737/LAB5_ROB/CE801/src/install/main_pkg'
