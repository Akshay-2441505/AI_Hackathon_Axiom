FROM python:3.11-slim

WORKDIR /app

# Skip Gradio's outbound telemetry/version-check calls - unnecessary network
# dependency during startup on constrained free-tier egress, and pure overhead.
ENV GRADIO_ANALYTICS_ENABLED=False
ENV MPLBACKEND=Agg

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pre-build matplotlib's font cache at image-build time instead of on every
# cold start - this rebuild is slow on the ~0.1 CPU a free-tier container gets.
RUN python -c "import matplotlib.pyplot as plt; plt.figure(); plt.close('all')"

EXPOSE 7860

CMD ["python", "app.py"]
