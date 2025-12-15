FROM python:3.13.2-bookworm

ENV PYTHONUNBUFFERED=1
ENV LD_LIBRARY_PATH="/usr/local/lib:/usr/lib:${LD_LIBRARY_PATH}"
ENV PKG_CONFIG_PATH="/usr/local/lib/pkgconfig:/usr/lib/x86_64-linux-gnu/pkgconfig"

# Install system dependencies
RUN apt update && apt update --fix-missing && apt install -y \
    bash \
    gcc \
    python3-dev \
    libpq-dev \
    musl-dev \
    make \
    pkg-config \
    cmake \
    build-essential \
    g++ \
    git \
    libprotobuf-dev \
    protobuf-compiler \
    libsndfile1 \
    ffmpeg \
    libsox-fmt-all \
    sox \
    && rm -rf /var/lib/apt/lists/*

# Clone and build sentencepiece
RUN git clone https://github.com/google/sentencepiece.git /tmp/sentencepiece \
    && cd /tmp/sentencepiece \
    && mkdir build \
    && cd build \
    && cmake .. -DSPM_USE_BUILTIN_PROTOBUF=OFF \
    && make -j$(nproc) \
    && make install \
    && cd / \
    && rm -rf /tmp/sentencepiece

RUN mkdir /app
WORKDIR /app

# Install Python packages
RUN pip install --no-binary sentencepiece sentencepiece
RUN pip install --no-cache-dir torch torchaudio --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir speechbrain

ENV USE_NNPACK=0 \
    USE_QNNPACK=1 \
    OMP_NUM_THREADS=2 \
    LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libgomp.so.1

# Copy and install requirements
COPY ./requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r ./requirements.txt

# Copy application files
COPY . .
RUN chmod +x ./deploy.sh