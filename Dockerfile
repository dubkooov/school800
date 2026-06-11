FROM python:3.13-bookworm

WORKDIR /schoolproject_django

# COPY . /schoolproject_django

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt update && apt install -y git poppler-utils wget curl iproute2 openresolv iptables

RUN pip install --upgrade pip
RUN pip install gunicorn
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
