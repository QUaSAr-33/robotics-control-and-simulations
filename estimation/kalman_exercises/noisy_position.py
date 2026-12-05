import numpy as np
import matplotlib.pyplot as plt
np.random.seed(0)
dt = 0.1
t = np.arange(0, 10, dt)
true_pos = 0.5 * t
true_vel = 0.5 * np.ones_like(t)
R_true = 0.5
measurements = true_pos + np.random.normal(0, np.sqrt(R_true), size=len(t))
x = np.array([[0],
              [0]])
P = np.eye(2)
F = np.array([[1, dt],
              [0, 1]])
H = np.array([[1, 0]])
Q = np.array([[1e-5, 0],
              [0, 1e-5]])
R = np.array([[1.614]])
estimates = []
for z in measurements:
    x_pred = F @ x
    P_pred = F @ P @ F.T + Q
    K = P_pred @ H.T @ np.linalg.inv(H @ P_pred @ H.T + R)
    x = x_pred + K @ (np.array([[z]]) - H @ x_pred)
    P = (np.eye(2) - K @ H) @ P_pred
    estimates.append(x[0,0])
plt.plot(t, true_pos, label="True")
plt.scatter(t, measurements, label="Measurements", s=10)
plt.plot(t, estimates, label="Kalman Estimate")
plt.legend()
plt.title("Tune Q and R")
plt.show()