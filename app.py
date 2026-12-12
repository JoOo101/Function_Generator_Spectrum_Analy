import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Function Generator & Spectrum Analyzer", layout="wide"
)
st.title("Function Generator & Spectrum Analyzer")

# إعدادات الزمن والعينات (مطابقة لـ LabVIEW: 0.1 ثانية وتردد أخذ عينات 1000 Hz)
fs = 1000.0
T = 0.1
N = int(fs * T)
t = np.linspace(0, T, N, endpoint=False)

# لوحة التحكم (نفس عناصر الـ Front Panel)
c1, c2, c3, c4 = st.columns(4)

with c1:
  mode = st.selectbox(
      "Selector (Waveform)",
      options=[
          "0 - Sine Wave",
          "1 - Square Wave",
          "2 - Triangle Wave",
          "3 - Mixed (All Signals)",
      ],
  )

with c2:
  sine_amp = st.number_input("Sine Amp (V)", min_value=0.0, value=50.0, step=5.0)
  sine_freq = st.number_input(
      "Sine Freq (Hz)", min_value=1.0, max_value=490.0, value=50.0, step=1.0
  )

with c3:
  squ_amp = st.number_input("Square Amp (V)", min_value=0.0, value=50.0, step=5.0)
  squ_freq = st.number_input(
      "Square Freq (Hz)", min_value=1.0, max_value=490.0, value=50.0, step=1.0
  )

with c4:
  tri_amp = st.number_input(
      "Triangle Amp (V)", min_value=0.0, value=50.0, step=5.0
  )
  tri_freq = st.number_input(
      "Triangle Freq (Hz)", min_value=1.0, max_value=490.0, value=50.0, step=1.0
  )

# توليد الموجات (نفس منطق الـ Case Structure)
sine_wave = sine_amp * np.sin(2 * np.pi * sine_freq * t)
square_wave = np.where(np.sin(2 * np.pi * squ_freq * t) >= 0, squ_amp, -squ_amp)
triangle_wave = (2 * tri_amp / np.pi) * np.arcsin(
    np.sin(2 * np.pi * tri_freq * t)
)

if mode.startswith("0"):
  signal = sine_wave
elif mode.startswith("1"):
  signal = square_wave
elif mode.startswith("2"):
  signal = triangle_wave
else:
  signal = sine_wave + square_wave + triangle_wave

# حساب الـ FFT Power Spectrum
freqs = np.fft.rfftfreq(N, d=1.0 / fs)
fft_vals = np.fft.rfft(signal)
power_spectrum = 2.0 * (np.abs(fft_vals) / N) ** 2
power_spectrum[0] /= 2.0

# عرض شاشتين Oscilloscope و Spectrum Analyzer جنب بعض
col1, col2 = st.columns(2)

with col1:
  fig_osc = go.Figure()
  fig_osc.add_trace(
      go.Scatter(x=t, y=signal, mode="lines", line=dict(color="#00FF66", width=2))
  )
  fig_osc.update_layout(
      title="Oscilloscope (Time Domain)",
      xaxis_title="Time (s)",
      yaxis_title="Amplitude (V)",
      template="plotly_dark",
      height=400,
  )
  st.plotly_chart(fig_osc, use_container_width=True)

with col2:
  fig_spec = go.Figure()
  fig_spec.add_trace(
      go.Scatter(
          x=freqs,
          y=power_spectrum,
          mode="lines",
          line=dict(color="#FFD700", width=2),
      )
  )
  fig_spec.update_layout(
      title="Spectrum Analyzer (Frequency Domain - FFT)",
      xaxis_title="Frequency (Hz)",
      yaxis_title="Power Spectrum (V² rms)",
      template="plotly_dark",
      height=400,
  )
  st.plotly_chart(fig_spec, use_container_width=True)
