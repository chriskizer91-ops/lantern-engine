"""Eight Pieces: which piece is on stage when, and what it plays.  music.py plays it, film.py draws it"""
ACTS=[ # piece, seconds, title, by
 ('window',15.4,'The window','Bach, Toccata in D minor'),
 ('sand',14.2,'The singing plate','R. Strauss, Thus Spoke Zarathustra'),
 ('water',14.6,'Still water','Satie, Gymnopédie No. 1'),
 ('ink',14.6,'Ink','Beethoven, Moonlight Sonata'),
 ('land',15.2,'The song as a country','Grieg, Morning Mood'),
 ('frost',13.4,'Frost','Tchaikovsky, Dance of the Sugar Plum Fairy'),
 ('flock',14.4,'Ten thousand birds','J. Strauss, The Blue Danube'),
 ('clock',25.6,'Midnight','Grieg, In the Hall of the Mountain King')]
T0=[];_t=0.
for _a in ACTS:T0.append(round(_t,3));_t+=_a[1]
TOTAL=round(_t,3)
START={a[0]:t for a,t in zip(ACTS,T0)}
