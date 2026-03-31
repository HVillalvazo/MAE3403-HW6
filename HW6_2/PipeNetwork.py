#region imports
from scipy.optimize import fsolve
import numpy as np
from Fluid import Fluid
from Node import Node
#endregion

# region class definitions
class PipeNetwork():
    #region constructor
    def __init__(self, Pipes=[], Loops=[], Nodes=[], fluid=Fluid()):
        '''
        The pipe network is built from pipe, node, loop, and fluid objects.
        :param Pipes: a list of pipe objects
        :param Loops: a list of loop objects
        :param Nodes: a list of node objects
        :param fluid: a fluid object
        '''
        #region attributes
        self.loops = Loops
        self.nodes = Nodes
        self.Fluid = fluid
        self.pipes = Pipes
        #endregion
    #endregion

    #region methods
    def findFlowRates(self):
        '''
        Analyze the pipe network and find the flow rates in each pipe using fsolve.
        Constraints: (i) no net flow into a node, (ii) no net head loss in each loop.
        :return: array of solved flow rates
        '''
        N = len(self.nodes) + len(self.loops)
        Q0 = np.full(N, 10)   # initial guess: 10 L/s in every pipe

        def fn(q):
            """
            Callback for fsolve. Updates pipe flow rates, then returns residuals
            for all node mass-balance and loop head-loss equations.
            :param q: array of flow rate guesses (one per pipe + extra for degenerate node)
            :return: list of residuals (should all be zero at solution)
            """
            # Update each pipe's flow rate from the solver's current guess
            for i in range(len(self.pipes)):
                self.pipes[i].Q = q[i]

            # Node flow-balance residuals (net flow into each node = 0)
            L  = self.getNodeFlowRates()

            # Loop head-loss residuals (net head loss around each loop = 0)
            L += self.getLoopHeadLosses()
            return L

        FR = fsolve(fn, Q0)
        return FR

    def getNodeFlowRates(self):
        qNet = [n.getNetFlowRate() for n in self.nodes]
        return qNet

    def getLoopHeadLosses(self):
        lhl = [l.getLoopHeadLoss() for l in self.loops]
        return lhl

    def getPipe(self, name):
        for p in self.pipes:
            if name == p.Name():
                return p

    def getNodePipes(self, node):
        l = []
        for p in self.pipes:
            if p.oContainsNode(node):
                l.append(p)
        return l

    def nodeBuilt(self, node):
        for n in self.nodes:
            if n.name == node:
                return True
        return False

    def getNode(self, name):
        for n in self.nodes:
            if n.name == name:
                return n

    def buildNodes(self):
        for p in self.pipes:
            if not self.nodeBuilt(p.startNode):
                self.nodes.append(Node(p.startNode, self.getNodePipes(p.startNode)))
            if not self.nodeBuilt(p.endNode):
                self.nodes.append(Node(p.endNode, self.getNodePipes(p.endNode)))

    def printPipeFlowRates(self):
        for p in self.pipes:
            p.printPipeFlowRate()

    def printNetNodeFlows(self):
        for n in self.nodes:
            print('net flow into node {} is {:0.4f} L/s'.format(n.name, n.getNetFlowRate()))

    def printLoopHeadLoss(self):
        for l in self.loops:
            print('head loss for loop {} is {:0.4f} m'.format(l.name, l.getLoopHeadLoss()))
    #endregion
# endregion
