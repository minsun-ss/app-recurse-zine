VERSION := $(shell cat pyproject.toml | grep version | cut -d '"' -f2)

dockertest:
	docker build -t rczine .
	docker run -p 8084:8080 --env-file zine-uat.env rczine

localtest:
	rczine app --port 8084

format:
	@pre-commit run --all-files

changelog:
	@echo "Updating changelog..."
	@git-cliff --unreleased --tag ${VERSION} --prepend changelog.md
