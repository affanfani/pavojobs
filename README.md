# insurance-regulatory-jobs

Web Scraping Automation for Regulatory Jobs and DB ingestion

# Setup

- docker installed on local
- Add the scraper python code inside the `scraper` directory

# Build

`docker build -t insurance-regulatory-jobs .`
`docker build --no-cache -t insurance-regulatory-jobs .`

# Run

`docker run insurance-regulatory-jobs example_1`

This command will execute the `example_.py` inside the `scrapers` directory

in order to run the other examples, you can replace the `example_1` with `example_2` or `example_3`

# CI/CD

- The CI/CD pipeline is set up to build and push the Docker image to AWS ECR.
- The image is tagged with the commit SHA.
- The image is pushed to the ECR repository based on the branch name. - for `develop` branch, the image is pushed to the `dev-ins-regulatory-jobs-ecr-repository` and for `main` branch, the image is pushed to the `prod-ins-regulatory-jobs-ecr-repository`.
- The image is pulled and run in the ECS cluster based on the branch name.

# Data Checking Job Github Action Job
Run data-checking-job.yml on Demand

- The data checking job is set up to run on the `develop` branch.
- The data checking job is set up to run on the `prod` branch.

# Terraform Infrastructure
- The terraform code is set up to create the EventBridge, ECS cluster, ECR repository, and the ECS task definition

The terraform code is setup in the `infra` directory. 
Any changes in `infra` directory and Push to `develop`  will trigger the run and apply for staging
and Push to `main` in `infra` directory will trigger the run and apply for production.

# High Level Architecture Diagram
![architecture](./img/architecture.png)
