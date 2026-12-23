# Price Checker

A scheduled price tracker that checks GPU and CPU prices and sends notifications to your phone through Pushbullet when they reach your target.

![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-automated-2088FF?logo=githubactions&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- Checks GPU and CPU prices
- Sends notifications through Pushbullet
- Runs automatically every day at 08:00 UTC
- Can also be started manually from GitHub Actions

## Requirements

- A GitHub repository
- A Pushbullet account and access token
- Python 3.11
- `gpu_cpu_tracker.py` and `gpu_cpu_lowest_price.py`

## Setup

1. Fork this repository.
2. Open **Settings → Secrets and variables → Actions** in your repository.
3. Select **New repository secret**.
4. Name the secret `PUSHBULLET_TOKEN` and enter your Pushbullet access token.
5. Make sure both Python scripts are in the repository root.
6. Save the workflow file as `.github/workflows/daily-price-check.yml`.

**Keep your token secret.** Store it as a GitHub Actions secret. Don’t paste it into your code or commit it to the repository.

## GitHub Actions workflow

This workflow runs both scripts every day at 08:00 UTC. You can also start it manually from the **Actions** tab.

```yaml
name: Daily Price Check

on:
  schedule:
    - cron: "0 8 * * *"
  workflow_dispatch:

jobs:
  price-check:
    runs-on: ubuntu-latest

    steps:
      - name: Check out repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: pip install requests beautifulsoup4 pushbullet.py

      - name: Run price tracker
        env:
          PUSHBULLET_TOKEN: ${{ secrets.PUSHBULLET_TOKEN }}
        run: python gpu_cpu_tracker.py

      - name: Check lowest prices
        env:
          PUSHBULLET_TOKEN: ${{ secrets.PUSHBULLET_TOKEN }}
        run: python gpu_cpu_lowest_price.py
```

## Dependencies

The workflow installs these packages automatically:

- `requests`
- `beautifulsoup4`
- `pushbullet.py`

## Notes

- The schedule uses UTC, so the local run time may differ depending on your time zone.
- Configure the scripts with the products and target prices you want to track.

## License

This project is licensed under the [MIT License](LICENSE).
````*
