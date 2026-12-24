# náhled vymodelovaného těla: python show.py full|top|leg
import numpy as np,sys
from grid import ortho
z=np.load('s1.npz');g=float(sys.argv[2]) if len(sys.argv)>2 else 0
rng=np.random.default_rng(1);c=None
if len(sys.argv)>3:
    pal=rng.uniform(.1,.75,(100,3));b=z['bid'];c=np.where(b[:,None]>=0,pal[b],[.4,.4,.4])
S={'top':[('F',.12,1.33,.62,g,.8),('B',.12,1.33,.62,g,.8),('L',.02,1.33,.62,g,.6)],'leg':[('F',.13,.5,1.1,g,.36),('B',.13,.5,1.1,g,.36),('L',.0,.5,1.1,g,.36)],'full':[('F',0,.9,1.86,g,.62),('B',0,.9,1.86,g,.62),('L',0.04,.9,1.86,g,.4)]}[sys.argv[1]]
ortho(z['v'],z['t'],S,'show.png',c,px=1200)
