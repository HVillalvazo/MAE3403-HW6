#region imports
import math
import numpy as np
import random as rnd
from scipy.optimize import fsolve
from Fluid import Fluid
#endregion

# region class definitions
class Pipe():
    #region constructor
    def __init__(self, Start='A', End='B', L=100, D=200, r=0.00025, fluid=Fluid()):
        '''
        Defines a generic pipe with orientation from lowest letter to highest, alphabetically.
        :param Start: the start node (string)
        :param End: the end node (string)
        :param L: the pipe length in m (float)
        :param D: the pipe diameter in mm (float)
        :param r: the pipe roughness in m (float)
        :param fluid: a Fluid object (typically water)
        '''
        #region attributes
        self.startNode = min(Start, End)
        self.endNode   = max(Start, End)
        self.length    = L
        self.r         = r
        self.fluid     = fluid

        self.d        = D / 1000.0               # diameter in m
        self.relrough = self.r / self.d           # relative roughness
        self.A        = math.pi / 4.0 * self.d**2  # cross-sectional area in m^2
        self.Q        = 10                        # initial guess in L/s
        self.vel      = self.V()
        self.reynolds = self.Re()
        #endregion
    #endregion

    #region methods
    def V(self):
        '''
        Calculate average velocity in the pipe for volumetric flow self.Q (in L/s).
        :return: average velocity in m/s
        '''
        # Q is in L/s -> convert to m^3/s by dividing by 1000
        self.vel = (self.Q / 1000.0) / self.A
        return self.vel

    def Re(self):
        '''
        Calculate the Reynolds number under current conditions.
        :return: Reynolds number (dimensionless)
        '''
        self.reynolds = self.fluid.rho * self.V() * self.d / self.fluid.mu
        return self.reynolds

    def FrictionFactor(self):
        """
        Calculate the Darcy friction factor based on laminar, turbulent or transitional flow.
        :return: the Darcy friction factor
        """
        Re = self.Re()
        rr = self.relrough

        def CB():
            cb = lambda f: 1 / (f**0.5) + 2.0 * np.log10(rr / 3.7 + 2.51 / (Re * f**0.5))
            result = fsolve(cb, 0.01)
            return result[0]

        def lam():
            return 64 / Re

        if Re >= 4000:
            return CB()
        if Re <= 2000:
            return lam()

        # Transitional: weighted blend using normalvariate
        CBff  = CB()
        Lamff = lam()
        mean  = Lamff + ((Re - 2000) / (4000 - 2000)) * (CBff - Lamff)
        sig   = 0.2 * mean
        return rnd.normalvariate(mean, sig)

    def frictionHeadLoss(self):
        '''
        Use the Darcy-Weisbach equation to find head loss (in m of fluid).
        Delta_p = f * (L/D) * (rho * V^2 / 2)
        Head loss h = Delta_p / (rho * g) = f * (L/D) * V^2 / (2*g)
        :return: head loss in m of water (always positive)
        '''
        g  = 9.81  # m/s^2
        ff = self.FrictionFactor()
        V  = self.V()
        hl = ff * (self.length / self.d) * (V**2) / (2 * g)
        return hl

    def getFlowHeadLoss(self, s):
        '''
        Return signed head loss accounting for traversal direction vs. flow direction.
        :param s: the node I'm starting from in the loop traversal
        :return: signed head loss in m of fluid
        '''
        nTraverse = 1 if s == self.startNode else -1
        nFlow     = 1 if self.Q >= 0 else -1
        return nTraverse * nFlow * self.frictionHeadLoss()

    def Name(self):
        return self.startNode + '-' + self.endNode

    def oContainsNode(self, node):
        return self.startNode == node or self.endNode == node

    def printPipeFlowRate(self):
        print('The flow in segment {} is {:0.4f} m^3/s'.format(self.Name(), self.Q / 1000.0))

    def getFlowIntoNode(self, n):
        '''
        Determine the flow rate into node n.
        :param n: node name (string)
        :return: +Q if pipe flows into n, -Q if pipe flows out of n
        '''
        if n == self.startNode:
            return -self.Q
        return self.Q
    #endregion
#endregion
