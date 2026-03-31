#region class definitions
class Fluid():
    #region constructor
    def __init__(self, mu=0.00089, rho=1000):
        '''
        default properties are for water
        :param mu: dynamic viscosity in Pa*s -> kg/(m*s)
        :param rho: density in kg/m^3
        '''
        #region attributes
        self.mu = mu         # dynamic viscosity in Pa*s
        self.rho = rho       # density in kg/m^3
        self.nu = mu / rho   # kinematic viscosity in m^2/s
        #endregion
    #endregion
#endregion
