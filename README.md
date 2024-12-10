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
