import os
BUILD=os.environ.get('NIGHTSHOW_BUILD',os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'build'))
