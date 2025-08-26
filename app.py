# app.py
# Streamlit app for Superdense Coding Simulation
# Run with: streamlit run app.py

import streamlit as st
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
import matplotlib.pyplot as plt

# --- Build the superdense coding circuit ---
def build_superdense_circuit(a: int, b: int) -> QuantumCircuit:
    q = QuantumRegister(2, "q")       # q0 = Alice, q1 = Bob
    c = ClassicalRegister(2, "c")     # c0,c1 = classical results
    qc = QuantumCircuit(q, c)

    # 1) Entanglement (Bell pair)
    qc.h(q[0])
    qc.cx(q[0], q[1])

    # 2) Alice encodes (a,b)
    if (a, b) == (0, 0):
        pass
    elif (a, b) == (0, 1):
        qc.x(q[0])
    elif (a, b) == (1, 0):
        qc.z(q[0])
    elif (a, b) == (1, 1):
        qc.z(q[0])
        qc.x(q[0])

    # 3) Bob decodes
    qc.cx(q[0], q[1])
    qc.h(q[0])

    # 4) Measure
    qc.measure(q[0], c[0])
    qc.measure(q[1], c[1])
    return qc

# --- Noise Model ---
def make_noise_model(p_single=0.02, p_two=0.05) -> NoiseModel:
    noise_model = NoiseModel()
    noise_model.add_all_qubit_quantum_error(depolarizing_error(p_single, 1), ['u', 'x', 'z', 'h'])
    noise_model.add_all_qubit_quantum_error(depolarizing_error(p_two, 2), ['cx'])
    return noise_model

# --- Simulate ---
def simulate(a: int, b: int, shots=1024, noisy=False):
    qc = build_superdense_circuit(a, b)
    if noisy:
        noise_model = make_noise_model()
        sim = AerSimulator(noise_model=noise_model)
    else:
        sim = AerSimulator()

    tqc = transpile(qc, sim)
    result = sim.run(tqc, shots=shots).result()
    counts = result.get_counts()

    # Most likely decoded result
    decoded = max(counts, key=counts.get)
    return qc, counts, decoded

# --- Streamlit App ---
st.title("🔒 Superdense Coding Simulator")
st.markdown("""
This app simulates **superdense coding**, where Alice sends **2 classical bits using just 1 qubit**
with the help of shared entanglement.
""")

# Input message
msg = st.radio("Choose Alice's 2-bit message:", ["00", "01", "10", "11"])
a, b = int(msg[0]), int(msg[1])

# Noise option
noisy = st.checkbox("Simulate with noise (realistic channel)", value=False)

if st.button("Send Message"):
    qc, counts, decoded = simulate(a, b, noisy=noisy)

    st.subheader("Quantum Circuit")
    st.pyplot(qc.draw(output="mpl"))

    st.subheader("Measurement Results (Counts)")
    fig, ax = plt.subplots()
    ax.bar(counts.keys(), counts.values())
    ax.set_xlabel("Decoded Result")
    ax.set_ylabel("Counts")
    st.pyplot(fig)

    st.subheader("Decoded Message by Bob")
    st.success(f"Bob decoded: **{decoded}** (Alice sent {msg})")
