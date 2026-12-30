"""the whole way: five stretches and the four places where they meet. SEAMS are fixed"""
import importlib
SEAMS=[(39.0, (1.24, 0.115, 1.83), (0.95, -0.05, 1.58), 52), (59.0, (-0.12, 0.74, 1.72), (-0.6, 0.52, 1.74), 52), (82.5, (-0.22, 0.48, 1.14), (-0.4, 0.26, 0.74), 52), (102.0, (1.05, 0.31, 0.28), (1.52, 0.4, -0.82), 54)]
KEYS=list(SEAMS);WORDS=[]
for n in(1,2,3,4,5):m=importlib.import_module(f"seg{n}");KEYS+=m.KEYS;WORDS+=m.WORDS
KEYS.sort(key=lambda k:k[0])
