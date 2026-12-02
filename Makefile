
# Real secrets (GOOGLE_MAPS_API_KEY) live in docker/.env, gitignored —
# see docker/.env.example. `-include` so a missing file doesn't break other targets.
-include docker/.env
export

# Local AWS profile/region whose credentials `sam local` passes to the Lambda.
# Override with e.g. `make run-post_detection AWS_PROFILE=dev`.
AWS_PROFILE ?= default
AWS_REGION ?= us-east-2

SAM_ARCH := $(shell uname -m | sed 's/x86_64/x86_64/;s/aarch64/arm64/;s/arm64/arm64/')

run:
	docker compose -f docker/docker-compose-development.yaml up -d

generate-migration:
	docker build -t insurance-broker-dev \
	--build-arg ALEMBIC_INI_PATH_ARG="alembic/alembic.ini" \
	--build-arg ALEMBIC_CMD_ARG="revision --autogenerate -m '${message}'" \
	-f docker/Dockerfile_Alembic . \
	&& docker run -v ./src:/app \
	--add-host=host.docker.internal:host-gateway \
	-e DB_HOST=host.docker.internal \
	-e DB_PORT=3310 \
	-e DB_NAME=insurance-broker \
	-e DB_USER=app_user \
	-e DB_PASSWORD=app_password \
	--rm insurance-broker-dev 


run-migration:
	docker build -t insurance-broker-dev \
	--build-arg ALEMBIC_INI_PATH_ARG="alembic/alembic.ini" \
	--build-arg ALEMBIC_CMD_ARG="upgrade head" \
	-f docker/Dockerfile_Alembic . \
	&& docker run -v ./src:/app \
	--add-host=host.docker.internal:host-gateway \
	-e DB_HOST=host.docker.internal \
	-e DB_PORT=3310 \
	-e DB_NAME=insurance-broker \
	-e DB_USER=app_user \
	-e DB_PASSWORD=app_password \
	--rm insurance-broker-dev

# Uso: make downgrade-migration rev=<revision|-1|base>
downgrade-migration:
	docker build -t insurance-broker-dev \
	--build-arg ALEMBIC_INI_PATH_ARG="alembic/alembic.ini" \
	--build-arg ALEMBIC_CMD_ARG="downgrade ${rev}" \
	-f docker/Dockerfile_Alembic . \
	-e DATABASE_URL='${DATABASE_URL:-mysql+pymysql://app_user:app_password@insurance-broker-mysql-local:3306/insurance-broker?charset=utf8mb4}' \
	--add-host=host.docker.internal:host-gateway \
	-e DB_HOST=host.docker.internal \
	-e DB_PORT=3310 \
	-e DB_NAME=insurance-broker \
	-e DB_USER=app_user \
	-e DB_PASSWORD=app_password \
	--rm insurance-broker-dev

build-post-detection-lambda:
	docker build -t face-detector-post-detection-lambda -f docker/Dockerfile_Lambda_Post_Detection .

publish-post-detection-lambda:
	scripts/publish_post_detection_lambda.sh

build-bff:
	docker build -t face-detector-bff -f docker/Dockerfile_BFF .

run-bff:
	docker compose -f docker/docker-compose-development.yaml up face-detector-bff

run-post_detection:
	sam build -t sam/template.yaml --no-cached \
	  --parameter-overrides  Architecture=$(SAM_ARCH) && \
	sam local invoke LambdaFunction \
	  --template .aws-sam/build/template.yaml \
	  --event sam/events/post_detection.json \
	  --profile $(AWS_PROFILE) \
	  --region $(AWS_REGION) \
	  --add-host=host.docker.internal:host-gateway \
	  --force-image-build \
	  --parameter-overrides "Architecture=$(SAM_ARCH)" \


