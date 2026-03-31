#region imports
from scipy.optimize import fsolve
from Resistor import Resistor
from VoltageSource import VoltageSource
from Loop import Loop
#endregion

#region class definitions
class ResistorNetwork():
    #region constructor
    def __init__(self):
        """
        The resistor network consists of Loops, Resistors and Voltage Sources.
        This is the constructor for the network and it defines fields for Loops, Resistors and Voltage Sources.
        You can populate these lists manually or read them in from a file.
        """
        #region attributes
        self.Loops = []       # initialize an empty list of loop objects in the network
        self.Resistors = []   # initialize an empty list of resistor objects in the network
        self.VSources = []    # initialize an empty list of source objects in the network
        #endregion
    #endregion

    #region methods
    def BuildNetworkFromFile(self, filename):
        """
        This function reads the lines from a file and processes the file to populate the fields
        for Loops, Resistors and Voltage Sources
        :param filename: string for file to process
        :return: nothing
        """
        FileTxt = open(filename, "r").read().split('\n')
        self.Resistors = []
        self.VSources = []
        self.Loops = []
        LineNum = 0
        FileLength = len(FileTxt)
        while LineNum < FileLength:
            lineTxt = FileTxt[LineNum].lower().strip()
            if len(lineTxt) < 1:
                pass  # skip blank lines
            elif lineTxt[0] == '#':
                pass  # skip comment lines
            elif "resistor" in lineTxt:
                LineNum = self.MakeResistor(LineNum, FileTxt)
            elif "source" in lineTxt:
                LineNum = self.MakeVSource(LineNum, FileTxt)
            elif "loop" in lineTxt:
                LineNum = self.MakeLoop(LineNum, FileTxt)
            LineNum += 1

    def MakeResistor(self, N, Txt):
        """
        Make a resistor object from reading the text file
        :param N: (int) Line number for current processing
        :param Txt: [string] the lines of the text file
        :return: updated line number
        """
        R = Resistor()   # instantiate a new Resistor object with defaults
        N += 1
        txt = Txt[N].lower()  # move to next line and make lowercase
        while "resistor" not in txt:
            if "name" in txt:
                R.Name = txt.split('=')[1].strip()
            if "resistance" in txt:
                R.Resistance = float(txt.split('=')[1].strip())
            N += 1
            txt = Txt[N].lower()
        self.Resistors.append(R)
        return N

    def MakeVSource(self, N, Txt):
        """
        Make a voltage source object from reading the text file
        :param N: (int) Line number for current processing
        :param Txt: [string] the lines of the text file
        :return: updated line number
        """
        VS = VoltageSource()
        N += 1
        txt = Txt[N].lower()
        while "source" not in txt:
            if "name" in txt:
                VS.Name = txt.split('=')[1].strip()
            if "value" in txt:
                VS.Voltage = float(txt.split('=')[1].strip())
            if "type" in txt:
                VS.Type = txt.split('=')[1].strip()
            N += 1
            txt = Txt[N].lower()
        self.VSources.append(VS)
        return N

    def MakeLoop(self, N, Txt):
        """
        Make a Loop object from reading the text file
        :param N: (int) Line number for current processing
        :param Txt: [string] the lines of the text file
        :return: updated line number
        """
        L = Loop()
        N += 1
        txt = Txt[N].lower()
        while "loop" not in txt:
            if "name" in txt:
                L.Name = txt.split('=')[1].strip()
            if "nodes" in txt:
                txt = txt.replace(" ", "")
                L.Nodes = txt.split('=')[1].strip().split(',')
            N += 1
            txt = Txt[N].lower()
        self.Loops.append(L)
        return N

    def AnalyzeCircuit(self):
        """
        Use fsolve to find currents in the resistor network.
        Network 1 has 3 unknown currents: I1, I2, I3
        :return: array of solved currents
        """
        i0 = [0.0, 0.0, 0.0]  # initial guess for [I1, I2, I3]
        i = fsolve(self.GetKirchoffVals, i0)
        print("I1 = {:0.1f}".format(i[0]))
        print("I2 = {:0.1f}".format(i[1]))
        print("I3 = {:0.1f}".format(i[2]))
        return i

    def GetKirchoffVals(self, i):
        """
        This function uses Kirchoff Voltage and Current laws to analyze this specific circuit.
        KVL:  The net voltage drop for a closed loop in a circuit should be zero.
        KCL:  The net current flow into a node in a circuit should be zero.

        Circuit layout (Network 1):
          b --[16V]--> a
          |             |
         [2Ω]ad       [2Ω]bc
          |             |
          d <--[1Ω]cd-- c
          |             |
         [32V]de       [4Ω]ce
          |             |
          e ----------- e

        Currents defined:
          I1 (i[0]): flows through resistors ad and bc (top loop current)
          I2 (i[1]): flows through resistor ce (bottom loop current)
          I3 (i[2]): flows through resistor cd (middle branch)

        :param i: [I1, I2, I3]
        :return: list of KVL and KCL residuals
        """
        # Assign currents to resistors in the top loop
        self.GetResistorByName('ad').Current = i[0]   # I1
        self.GetResistorByName('bc').Current = i[0]   # I1
        self.GetResistorByName('cd').Current = i[2]   # I3
        # Assign current in bottom branch
        self.GetResistorByName('ce').Current = i[1]   # I2

        # KCL at node c: I1 flows in (through bc), I2 flows out (ce), I3 flows out (cd)
        # net = I1 - I2 - I3 = 0  =>  store as sum([I1, -I2, -I3])
        Node_c_Current = sum([i[0], -i[1], -i[2]])

        KVL = self.GetLoopVoltageDrops()   # two loop equations
        KVL.append(Node_c_Current)          # one node equation
        return KVL

    def GetElementDeltaV(self, name):
        """
        Retrieve the voltage change for a circuit element (resistor or voltage source) by name.
        For resistors: returns -I*R (voltage drops in direction of current/traversal)
        For voltage sources: returns +V if traversing a->b, -V if traversing b->a
        :param name: two-character string of node names in traversal order
        :return: signed voltage change (float)
        """
        for r in self.Resistors:
            if name == r.Name:
                return -r.DeltaV()
            if name[::-1] == r.Name:
                return r.DeltaV()
        for v in self.VSources:
            if name == v.Name:
                return v.Voltage
            if name[::-1] == v.Name:
                return -v.Voltage

    def GetLoopVoltageDrops(self):
        """
        Calculates the net voltage drop around each closed loop.
        :return: list of net voltage drops (should be zero when solved)
        """
        loopVoltages = []
        for L in self.Loops:
            loopDeltaV = 0
            for n in range(len(L.Nodes)):
                if n == len(L.Nodes) - 1:
                    name = L.Nodes[n] + L.Nodes[0]
                else:
                    name = L.Nodes[n] + L.Nodes[n + 1]
                loopDeltaV += self.GetElementDeltaV(name)
            loopVoltages.append(loopDeltaV)
        return loopVoltages

    def GetResistorByName(self, name):
        """
        Retrieve a resistor object from self.Resistors by name.
        :param name: resistor name string
        :return: Resistor object
        """
        for r in self.Resistors:
            if r.Name == name:
                return r
    #endregion


class ResistorNetwork_2(ResistorNetwork):
    """
    Inherits from ResistorNetwork.  Overrides AnalyzeCircuit and GetKirchoffVals
    to handle the second (5-current) circuit which adds a 5Ω resistor in parallel
    with the 32V source.

    Network 2 topology (nodes a,b,c,d,e,f):
      b --[16V]--> a
      |             |
     [2Ω]bc       [2Ω]ad
      |             |
      c --[1Ω]cd--> d
      |             |    \\
     [4Ω]ce       [5Ω]de  (I4 through de)
      |             |
      e --[32V]--> f
      ^             ^
      I5 enters e   I5 exits somewhere

    Currents:
      I1 (i[0]): top loop, through ad and bc
      I2 (i[1]): right side, through de (and be direction)
      I3 (i[2]): middle branch, through cd
      I4 (i[3]): through 5Ω resistor de
      I5 (i[4]): bottom branch through ce
    """
    #region constructor
    def __init__(self):
        super().__init__()
    #endregion

    #region methods
    def AnalyzeCircuit(self):
        """
        Polymorphic override: Network 2 has 5 unknown currents (I1..I5).
        Uses the file ResistorNetwork_2.txt which models the 5Ω in parallel
        with the 32V source via nodes d-e-f with a wire d-f.
        :return: array of 5 solved currents
        """
        i0 = [0.0, 0.0, 0.0, 0.0, 0.0]  # initial guess for 5 currents
        i = fsolve(self.GetKirchoffVals, i0)
        print("I1 = {:0.4f}".format(i[0]))
        print("I2 = {:0.4f}".format(i[1]))
        print("I3 = {:0.4f}".format(i[2]))
        print("I4 = {:0.4f}".format(i[3]))
        print("I5 = {:0.4f}".format(i[4]))
        return i

    def GetKirchoffVals(self, i):
        """
        Polymorphic override for Network 2.
        Network 2 has a 5Ω resistor (de) in parallel with the 32V source (ef),
        modelled with a short-circuit wire df (0Ω) so that nodes d and f bracket
        the 5Ω and the source sits between e and f.

        Currents:
          I1 (i[0]): through resistors ad and bc  (top loop)
          I2 (i[1]): through resistor ce           (left-bottom branch)
          I3 (i[2]): through resistor cd           (middle branch)
          I4 (i[3]): through resistor de           (5Ω parallel resistor)
          I5 (i[4]): the external supply current   (through df wire, 0Ω)

        KCL nodes:
          node c: I1 (in via bc) = I2 (out via ce) + I3 (out via cd)
          node d: I3 (in via cd) + I5 (in via df) = I4 (out via de)
          node e: I4 (in via de) + I2 (in via ce) = 0 (both flow into e, source pulls out)

        KVL loops (3 loops from file):
          L1: a,b,c,d  -> top loop
          L2: c,d,e    -> left-middle loop
          L3: d,f,e    -> right loop (5Ω vs source)

        :param i: [I1, I2, I3, I4, I5]
        :return: list of 5 residuals (3 KVL + 2 KCL)
        """
        # Assign currents to named resistors
        self.GetResistorByName('ad').Current = i[0]   # I1
        self.GetResistorByName('bc').Current = i[0]   # I1
        self.GetResistorByName('cd').Current = i[2]   # I3
        self.GetResistorByName('ce').Current = i[1]   # I2
        self.GetResistorByName('de').Current = i[3]   # I4 (5Ω)
        self.GetResistorByName('df').Current = i[4]   # I5 (wire, 0Ω)

        # KCL at node c: I1 in, I2 and I3 out  =>  I1 - I2 - I3 = 0
        Node_c = i[0] - i[1] - i[2]

        # KCL at node d: I3 and I5 in, I4 out  =>  I3 + I5 - I4 = 0
        Node_d = i[2] + i[4] - i[3]

        # Build KVL equations from the loops defined in the file (3 loops)
        KVL = self.GetLoopVoltageDrops()   # returns list of 3 values

        KVL.append(Node_c)
        KVL.append(Node_d)
        return KVL
    #endregion
#endregion
