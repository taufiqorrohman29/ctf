FROM sagemath/sagemath:10.8

WORKDIR /opt/challenge

COPY requirements-sage.txt /opt/challenge/requirements-sage.txt
RUN sage -python -m pip install --no-cache-dir --upgrade pip && \
    sage -python -m pip install --no-cache-dir -r /opt/challenge/requirements-sage.txt

COPY . /opt/challenge

CMD ["bash"]
