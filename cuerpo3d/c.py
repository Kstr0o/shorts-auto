# Plano C: la epidermis de muy cerca, celula a celula. La tira plana (piel) se enrosca hasta cerrarse (pared del saco): lo que caia hacia fuera cae hacia dentro.
from base import *
from scipy.spatial.transform import Rotation as Rot
RAD = 2.35; LAR = 2 * np.pi * RAD * .965            # largo de la tira y radio (de la capa de abajo) cuando se cierra
FIL = 5                                            # filas en profundidad
def esfera(nu=9, nv=14):
    t = np.linspace(0, np.pi, nu); a = np.linspace(0, 2 * np.pi, nv, endpoint=False); T, A = np.meshgrid(t, a, indexing='ij'); return np.stack([np.sin(T) * np.cos(A), np.sin(T) * np.sin(A), np.cos(T)], -1).reshape(-1, 3), rejilla(nu, nv, True)
ESF, EF = esfera(); CAJ = np.sign(ESF) * np.abs(ESF) ** .72        # celula: bola tirando a caja

def celulas(sem=1):
    """Lista de (u, profundidad, v, semiejes, tipo, giro). v = altura desde la capa de abajo."""
    g = np.random.default_rng(sem); L = []
    for tipo, v, a, c, n in ((0, .125, .066, .125, 112), (1, .315, .082, .080, 89), (1, .465, .090, .070, 81), (1, .598, .100, .062, 72), (2, .708, .122, .042, 59), (2, .785, .140, .032, 52)):
        for k in range(FIL):
            for i in range(n): u = (i + .5 * ((k + tipo) % 2) + g.normal(0, .07)) / n * LAR - LAR / 2; L.append((u, .17 * k + g.normal(0, .012), v + g.normal(0, .010), a * g.uniform(.92, 1.06), .092, c * g.uniform(.9, 1.1), tipo, g.normal(0, .10)))
    return np.array(L)
def escamas(sem=2):
    g = np.random.default_rng(sem); L = []
    for j in range(6):
        for k in range(FIL):
            for i in range(54): L.append(((i + g.uniform(-.3, .3) + .5 * (j % 2)) / 54 * LAR - LAR / 2, .17 * k + g.normal(0, .03), .835 + .030 * j + g.normal(0, .006), .165 * g.uniform(.8, 1.15), .115, .009, 3, g.normal(0, .07 + .03 * j)))
    return np.array(L)
CEL, ESC = celulas(), escamas()

def dobla(U, Y, Vv, cie):
    """cie 0 = tira plana, 1 = anillo cerrado con un hueco arriba"""
    if cie < 1e-3: return np.stack([U, Y, Vv - .5], -1)
    k = cie / RAD; f = U * k; r = 1 / k - Vv; z0 = lerp(-.5, -RAD, cie); return np.stack([r * np.sin(f), Y, z0 + 1 / k - r * np.cos(f)], -1)

def bloque(L, forma, cie, ond=0.):
    n = len(L); m = len(forma); u, y, v, a, b, c, tipo, gi = [L[:, i:i + 1] for i in range(8)]; X, Y, Z = forma[:, 0] * a, forma[:, 1] * b, forma[:, 2] * c; cg, sg = np.cos(gi), np.sin(gi)
    return dobla(u + X * cg - Z * sg, y + Y, v + X * sg + Z * cg + ond * np.sin(u * 3), cie).reshape(-1, 3)
def caras(n, m, F): return (F[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 4)

def disco(nr=5, na=12, sem=4):
    """Escama: placa fina de borde irregular y un poco abarquillada."""
    g = np.random.default_rng(sem); r = np.linspace(0, 1, nr); a = np.linspace(0, 2 * np.pi, na, endpoint=False); bo = 1 + .16 * np.sin(3 * a + 1) + .10 * np.sin(5 * a + 2.); R_, A = np.meshgrid(r, a, indexing='ij'); X = R_ * bo * np.cos(A); Y = R_ * bo * np.sin(A); Z = .9 * R_ ** 2 * np.sin(2 * A + .6)
    up = np.stack([X, Y, Z + 1 - .8 * R_ ** 3], -1).reshape(-1, 3); dn = np.stack([X, Y, Z - 1 + .8 * R_ ** 3], -1).reshape(-1, 3); F = rejilla(nr, na, True); k = nr * na; i = np.arange(k).reshape(nr, na)[-1]; j = np.roll(i, -1); return np.concatenate([up, dn]), np.concatenate([F, F[:, ::-1] + k, np.stack([i, j, j + k, i + k], -1)])
DIS, DF = disco()

def materiales():
    M = {}
    s = Nodos('celula'); p = s.attr('p0').outputs[1]; t = s.attr('tipo').outputs[2]; nu = s.attr('nuc').outputs[2]; n = s.ruido(p, 9., 4.)
    c = s.mezcla(s.rango(t, 0., 1.), (.80, .16, .30), (.95, .42, .40)); c = s.mezcla(s.rango(t, 1., 2.), c, (.97, .62, .46)); c = s.mezcla(s.mat('MULTIPLY', s.rango(n, .3, .7), .30), c, (.70, .15, .22)); c = s.mezcla(nu, c, (.20, .03, .20))
    M['celula'] = s.fin(Base_Color=c, Roughness=.30, Subsurface_Weight=.75, Subsurface_Radius=(.10, .035, .04), Subsurface_Scale=1., Coat_Weight=.4, Coat_Roughness=.14, Normal=s.relieve(n, .35, .02))
    s = Nodos('escama'); p = s.attr('p0').outputs[1]; n = s.ruido(p, 6., 5., .62); c = s.mezcla(s.rango(n, .3, .7), (.88, .56, .24), (.98, .82, .54)); M['escama'] = s.fin(Base_Color=c, Roughness=.40, Subsurface_Weight=.5, Subsurface_Radius=(.06, .04, .02), Subsurface_Scale=1., Coat_Weight=.25, Coat_Roughness=.2, Normal=s.relieve(n, .6, .02)); return M

def pinta_tira(M, cie):
    m = len(CAJ); V = bloque(CEL, CAJ, cie); nuc = np.where(ESF[:, 1] < .2, ss(.50, .40, np.hypot(ESF[:, 0], ESF[:, 2])), 0.); N = len(CEL); nn = (nuc[None] * (CEL[:, 6:7] < 2)).ravel(); p0 = (CEL[:, None, [0, 1, 2]] + CAJ[None] * CEL[:, None, [3, 4, 5]]).reshape(-1, 3)
    malla('celulas', V, caras(N, m, EF), M['celula'], dict(p0=p0, nuc=nn, tipo=np.repeat(CEL[:, 6], m)))
    V = bloque(ESC, DIS, cie); p0 = (ESC[:, None, [0, 1, 2]] + DIS[None] * [.2, .2, .02]).reshape(-1, 3); malla('corneo', V, caras(len(ESC), len(DIS), DF), M['escama'], dict(p0=p0))

def escamas_sueltas(M, C, Q, tam, nombre='sueltas', mat='escama', sem=9):
    """Placas en las posiciones C (n,3) con giros Q (Rotation) y tamaño tam (n,)."""
    g = np.random.default_rng(sem); n = len(C); f = DIS[None] * np.stack([tam, tam * .85, np.full(n, .012)], -1)[:, None]; R = Q.as_matrix(); V = np.einsum('nij,nmj->nmi', R, f) + C[:, None]
    malla(nombre, V.reshape(-1, 3), caras(n, len(DIS), DF), M[mat], dict(p0=(DIS[None] * [.2, .2, .02] + g.uniform(-9, 9, (n, 1, 3))).reshape(-1, 3)))

def monta():
    limpia(); M = materiales(); mundo((.012, .016, .03), .8); luz('key', (-3.5, -5, 4), (0, 0, 0), 330, 2.5, (1, .95, .88)); luz('fill', (5, -5, -1), (0, 0, 0), 120, 4, (1, .9, .9)); luz('rim', (2, 5, 3), (0, 0, 0), 420, 2.5, (1, .80, .65)); luz('rim2', (-4, 4, -2), (0, 0, 0), 200, 2.5, (.65, .75, 1)); return M
