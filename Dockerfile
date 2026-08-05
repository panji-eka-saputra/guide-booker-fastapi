FROM public.ecr.aws/lambda/python:3.10

RUN yum install -y gcc gcc-c++ make zlib-devel libjpeg-turbo-devel && yum clean all

COPY requirements.txt ${LAMBDA_TASK_ROOT}/requirements.txt
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements.txt

COPY apps ${LAMBDA_TASK_ROOT}/apps

CMD ["apps.main.handler"]