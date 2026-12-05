import numpy as np
import matplotlib.pyplot as plt

# Discrete state space
x = np.linspace(0, 10, 100)

# Initial belief (Gaussian)
def gaussian(x, mu, sigma):
    return np.exp(-0.5 * ((x - mu)/sigma)**2)

belief = gaussian(x, mu=2, sigma=0.5)
belief /= np.sum(belief)


def predict(belief, movement, motion_noise):
    new_belief = np.zeros_like(belief)

    for i in range(len(x)):
        for j in range(len(x)):
            prob = gaussian(x[i], x[j] + movement, motion_noise)
            new_belief[i] += prob * belief[j]

    return new_belief / np.sum(new_belief)



def update(belief, measurement, sensor_noise):
    likelihood = gaussian(x, measurement, sensor_noise)
    new_belief = belief * likelihood
    return new_belief / np.sum(new_belief)


belief = predict(belief, movement=1.0, motion_noise=0.3)
belief = update(belief, measurement=3.0, sensor_noise=0.5)

plt.plot(x, belief)
plt.title("Updated Belief")
plt.show()


