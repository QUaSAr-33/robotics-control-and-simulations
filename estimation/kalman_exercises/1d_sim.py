import matplotlib.pyplot as plt
import numpy as np
dt = 0.1
T = 10
t = np.arange(0,T,dt)
k = 0.5
x = 0
x_his = []
z_his = []
for ti in t:
    z = np.sin(ti)
    e = z - x
    x = x + k * e
    x_his.append(x)
    z_his.append(z)
plt.plot(t,x_his,label="Estimated x")
plt.plot(t,z_his,label="Measurement z")
plt.legend()
plt.grid()
plt.show()