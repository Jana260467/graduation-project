# Unit 6 – Neural networks and how they learn

**Outcome:** LO06 · **Reading:** AIMA Ch. 21.1–21.4 · **Weeks:** 10–11

## 6.1 The perceptron
Output = step(w · x + b). It learns with the **perceptron rule** w ← w + η (y − ŷ) x.
It can represent only **linearly separable** functions: AND and OR yes, **XOR no**. A hidden layer fixes this.

## 6.2 Multi-layer networks
Layers of units: each computes a = g(w · x + b), where g is an **activation function**:
- sigmoid σ(z) = 1/(1+e^(−z)) – output in (0,1); saturates → small gradients.
- tanh – output in (−1,1).
- **ReLU** max(0, z) – cheap, does not saturate for z > 0; the default in hidden layers.
- softmax – turns the output layer into class probabilities.
Without a non-linear activation, any number of layers collapses into one linear function.

## 6.3 Loss and gradient descent
A **loss function** measures error: mean squared error for regression, **cross-entropy** for classification.
**Gradient descent** updates every weight against the gradient: w ← w − η ∂L/∂w.
- Learning rate η too large → overshoots and diverges; too small → very slow.
- **Stochastic / mini-batch** gradient descent uses a few examples per step: noisier but much faster.

## 6.4 Back-propagation
Computes all gradients efficiently with the **chain rule**, from the output layer back to the input:
1. Forward pass: compute activations and the loss.
2. Backward pass: the error at the output is propagated backwards; each weight's gradient = (error at its
   output unit) × (activation at its input).
3. Update the weights with gradient descent.
**Vanishing gradients:** with many sigmoid layers the product of small derivatives shrinks towards zero;
ReLU, good initialisation and residual connections help.

## 6.5 Training in practice
Split data, normalise inputs, watch training *and* validation loss per epoch. Validation loss rising while
training loss falls = over-fitting → **early stopping**, **dropout**, **weight decay**, more data.

## Worked example
One sigmoid neuron, x = 1, w = 0.5, b = 0, target y = 1, loss L = ½(y − a)².
z = 0.5, a = σ(0.5) ≈ 0.622. ∂L/∂a = −(1 − 0.622) = −0.378; ∂a/∂z = a(1−a) ≈ 0.235; ∂z/∂w = x = 1.
∂L/∂w ≈ −0.378 × 0.235 ≈ −0.089. With η = 1: w ← 0.5 + 0.089 = 0.589 → output moves towards 1.

## Key points
- Non-linear activations are what make depth useful.
- Gradient descent + back-propagation (chain rule) is how all weights are learnt.
- Monitor validation loss; regularise to fight over-fitting.
