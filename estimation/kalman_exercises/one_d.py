X = 0.0    # Position
P = 1.0    # Uncertianity

R = 0.5    # Measurement Noise

measurements = [1,2,1.5,2.2,1.8]

for z in measurements:
    x_pred = X
    p_pred = P

    # Kalman Filter

    K = p_pred/(p_pred + R)

    X = x_pred + K * (p_pred + R)
    P = (1 - K) * p_pred
    print(f"Estimate: {X:.3f}, Uncertianity: {P:.3f}")
