import numpy as np

dt = 1.0

# State: [position, velocity]
x = np.array([[0],
              [1]])

# Covariance
P = np.eye(2)

# State transition
F = np.array([[1, dt],
              [0, 1]])

# Measurement matrix
H = np.array([[1, 0]])

# Noise matrices
Q = np.array([[0.01, 0],
              [0, 0.01]])

R = np.array([[0.5]])

measurements = [1, 2, 3, 2.5, 2]

for z in measurements:
    # Prediction
    x_pred = F @ x
    P_pred = F @ P @ F.T + Q

    # Kalman Gain
    K = P_pred @ H.T @ np.linalg.inv(H @ P_pred @ H.T + R)

    # Update
    x = x_pred + K @ (np.array([[z]]) - H @ x_pred)
    P = (np.eye(2) - K @ H) @ P_pred

    print(f"Position: {x[0,0]:.3f}, Velocity: {x[1,0]:.3f}")