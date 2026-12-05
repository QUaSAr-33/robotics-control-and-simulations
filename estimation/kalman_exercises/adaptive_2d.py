import numpy as np
import matplotlib.pyplot as plt


dt = 0.1
steps = 200


true_x = 0
true_v = 0.5


x = 0
v = 0


P11 = 1
P12 = 0
P21 = 0
P22 = 1


Q11 = 1e-6
Q12 = 0
Q21 = 0
Q22 = 1e-4


R = 1


true_positions = []
measurements = []
estimates = []
velocities = []


for i in range(steps):

    
    true_x = true_x + true_v * dt
    z = true_x + np.random.normal(0, 1)  


    x_bar = x + v * dt
    v_bar = v

   
    P11_bar = P11 + dt*(P21 + P12) + dt*dt*P22 + Q11
    P12_bar = P12 + dt*P22 + Q12
    P21_bar = P21 + dt*P22 + Q21
    P22_bar = P22 + Q22

   
    S = P11_bar + R

    K1 = P11_bar / S
    K2 = P21_bar / S

  
    error = z - x_bar

    x = x_bar + K1 * error
    v = v_bar + K2 * error

  
    P11 = (1 - K1) * P11_bar
    P12 = (1 - K1) * P12_bar
    P21 = P21_bar - K2 * P11_bar
    P22 = P22_bar - K2 * P12_bar

 
    true_positions.append(true_x)
    measurements.append(z)
    estimates.append(x)
    velocities.append(v)


plt.figure(figsize=(10,6))

plt.subplot(2,1,1)
plt.plot(true_positions, label="True")
plt.scatter(range(steps), measurements, s=10, label="Measurement")
plt.plot(estimates, label="Estimate")
plt.legend()
plt.title("Position")

plt.subplot(2,1,2)
plt.plot(velocities, label="Velocity Estimate")
plt.axhline(true_v, linestyle='--', label="True Velocity")
plt.legend()
plt.title("Velocity")

plt.tight_layout()
plt.show()