FROM python:3.11.4-slim-buster
ENV VIRTUAL_ENV=/opt/venv
RUN python3.11 -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
WORKDIR /ash
ENV PIP_NO_CACHE_DIR=1 PYTHONUNBUFFERED=1 TZ=Asia/Kolkata
RUN apt-get update && apt-get upgrade -y
RUN python3.11 -m pip install -U pip
RUN pip3 install -U wheel setuptools
RUN apt-get install -y neofetch sudo ffmpeg
RUN sudo apt-get install -y apt-utils build-essential
RUN apt-get install libpq-dev libxml2-dev libxslt-dev python3-dev -y
COPY . .
RUN pip3 install -U Cython && pip3 install --no-cache-dir -U -r requirements.txt
RUN rm -rf requirements.txt
RUN apt-get update && apt-get autoremove -y
RUN apt-get clean && rm -rf /var/lib/apt/lists/* ~/.thumbs/* ~/.cache
CMD ["python3.11", "-m", "SaitamaRobot"]
