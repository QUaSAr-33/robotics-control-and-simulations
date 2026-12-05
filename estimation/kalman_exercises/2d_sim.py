import matplotlib.pyplot as plt
import numpy as np
dt = 0.1
T = 10
t = np.arange(0,T,dt)
k1 = 0.1
k2 = 0.6
k3 = 0.3
x = 0
v = 0

x_his = []
z_his = []
v_his = []
for i in t:
    x_prev = x
    v_prev = v
    x_temp = x_prev + k1 * v_prev
    z = np.random.normal(0,0.5)
    m = z - x_temp
    a = k2 * m
    b = k3 * m
    x = a + x_temp
    v = b + 0.1 * v_prev
    x_his.append(x)
    v_his.append(v)
    z_his.append(z)
plt.plot(t,x_his,label="x")
plt.plot(t,z_his,label="z")
plt.plot(t,v_his,label="v")
plt.legend()
plt.grid()
plt.show()
