"""A line that houses face, shared by the generators of the new towns."""
import numpy as np
def nof(e): return np.array([e[1], -e[0]])
class Side:
    """A line that houses face: points every half metre, the street on its right"""
    def __init__(s, P): s.P = np.asarray(P, float); s.S = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]; s.L = float(s.S[-1])
    def pt(s, t):
        if t < 0: a, c = s.P[0], s.P[min(3, len(s.P) - 1)]; return a + (c - a) / np.hypot(*(c - a)) * t
        if t > s.L: a, c = s.P[-1], s.P[max(-4, -len(s.P))]; return a + (a - c) / np.hypot(*(a - c)) * (t - s.L)
        return np.array([np.interp(t, s.S, s.P[:, 0]), np.interp(t, s.S, s.P[:, 1])])
    def face(s, t, h=2.7): e = s.pt(t + h) - s.pt(t - h); return nof(e / np.hypot(*e))      # which way a house looks here: half way between its neighbours
    def at(s, t): e = s.pt(t + 1.2) - s.pt(t - 1.2); e = e / np.hypot(*e); return s.pt(t), e, nof(e)
