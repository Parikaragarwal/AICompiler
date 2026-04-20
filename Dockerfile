# 1. Start with Python 3.10 on Debian 11 (Bullseye)
FROM python:3.10-bullseye

# 2. Install the system libraries CompilerGym needs
RUN apt-get update && apt-get install -y \
    libtinfo5 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 3. FORCE the exact versions of the build tools and NumPy first!
RUN pip install --no-cache-dir setuptools==65.5.0 wheel==0.38.0 "numpy<2.0.0"

# 4. Then install your requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your code
COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]