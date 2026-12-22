FROM mcr.microsoft.com/playwright/python:v1.55.0-noble
RUN pip install --no-cache-dir playwright==1.55.0
COPY browser.py /opt/browser.py
USER pwuser
ENTRYPOINT ["python","-I","-B","/opt/browser.py"]
