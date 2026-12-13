# Use a stable Python environment
FROM python:3.11

# System libraries required by OpenCV / Docling OCR
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file first to cache dependencies
COPY backend/requirements.txt .

# Install CPU PyTorch wheels + backend dependencies (avoids multi-GB CUDA wheels on cpu-basic)
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

# Pre-download Docling layout, table, and OCR models during image build
ENV DOCLING_ARTIFACTS_PATH=/app/.docling_models
RUN mkdir -p /app/.docling_models \
    && docling-tools models download --output-dir /app/.docling_models layout tableformer rapidocr \
    && chmod -R a+rX /app/.docling_models

# Copy the rest of the backend files into the container
COPY backend/ .

# Expose port 7860 (Mandatory for Hugging Face Spaces)
EXPOSE 7860

# Start the FastAPI server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]