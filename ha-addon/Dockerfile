FROM python:3.12-alpine
ARG GROUPIE_REF=main
ADD https://raw.githubusercontent.com/cascodigital/groupie/${GROUPIE_REF}/index.html /app/index.html
ADD https://raw.githubusercontent.com/cascodigital/groupie/${GROUPIE_REF}/companion/npserver.py /app/companion/npserver.py
COPY run.py /run.py
CMD ["python3", "-u", "/run.py"]
