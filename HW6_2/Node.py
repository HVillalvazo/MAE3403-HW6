#region class definitions
class Node():
    #region constructor
    def __init__(self, Name='a', Pipes=[], ExtFlow=0):
        '''
        A node in a pipe network.
        :param Name: name of the node
        :param Pipes: a list/array of pipes connected to this node
        :param ExtFlow: any external flow into (+) or out (-) of this node in L/s
        '''
        #region attributes
        self.name    = Name
        self.pipes   = Pipes
        self.extFlow = ExtFlow
        #endregion
    #endregion

    #region methods
    def getNetFlowRate(self):
        '''
        Calculate the net flow rate into this node in L/s.
        External flows count as positive (into) or negative (out of) node.
        :return: net flow rate into node (should be zero in a balanced network)
        '''
        Qtot = self.extFlow   # start with the external flow contribution
        for p in self.pipes:
            Qtot += p.getFlowIntoNode(self.name)
        return Qtot
    #endregion
#endregion
