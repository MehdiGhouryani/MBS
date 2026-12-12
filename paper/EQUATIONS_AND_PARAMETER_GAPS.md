# Motor and pump equations — parameter status

This implementation isolates the three equation forms reported by Bakouri et al. (2022).

## Implemented equations

Motor electrical equation (Eq. 1):

    v = k*omega + R*I + L*dI/dt

Motor mechanical equation (Eq. 2):

    T = J*d(omega)/dt + a*Q^2*omega + b*Q*omega^2 + c*omega + d*omega^3

Pump head equation (Eq. 3):

    deltaP = e + f*Q^3 + g*omega^2

The function conventions follow the existing reconstruction: Q in L/min, angular speed in rad/s, pressure in mmHg, and time in seconds.

## Parameter provenance

The article provides the equation forms but does not fully publish numerical values for k, R, L, J, a, b, c, d, e, f, and g. This module therefore has no default values for these coefficients. Callers must supply them explicitly from a traceable source or a documented identification procedure.

Numbers used in unit tests are synthetic fixtures for algebraic verification only. They are not physiological parameters and must never be used in a paper-reproduction run.

## Scope of this batch

The three equations are now independent, explicit-parameter functions with unit tests. They are not yet coupled to the cannula hydraulics, pump-flow state, or cardiovascular ODE. Closed-loop integration is intentionally deferred until parameter provenance and unit conventions are established.
