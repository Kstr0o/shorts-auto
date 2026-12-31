# La leyenda de los ojos blancos: no te persigue, te avisa. Cada plano: preparar(E) una vez y mover(E, t, d) por fotograma (t segundos del plano, d duracion).
import bpy, math, random, numpy as np
from mathutils import Vector
import noche
from comun import *
import comun

FRASES = ["You're not playing alone.", "He's at your window.", "He has your face.", "Update after update says it. Removed Herobrine.", "So why is he still here?", "Your torches go out. One by one.", "He's inside.",
          "So you delete the world.", "But you forgot something.", "You were still in it.", "That's why they keep removing him.", "There's always a new one.", "Then you see a light in a window.", "You try to warn them:"]
PAUSA = [.18, .15, .25, .30, .25, .20, .30, .25, .25, .35, .22, .35, .25, 0]
BLOQUES = [(0, 2), (3, 4), (5, 6), (7, 9), (10, 11), (12, 13)]
ENTRA = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, (9, .55, 0), 10, 11, 12, 13]
tiempos = lambda voz=None: comun.tiempos(FRASES, PAUSA, voz)
cortes = lambda T: comun.cortes(T, ENTRA, .06)
construir = noche.Noche
