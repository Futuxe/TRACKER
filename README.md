# Price Checker

A scheduled price tracker that checks GPU and CPU prices and sends notifications to your phone through Pushbullet when prices reach your target.

## Features

- Checks prices once a day using GitHub Actions
- Can be run manually from the Actions tab
- Sends notifications through Pushbullet
- Runs separate scripts for price tracking and lowest-price checks

## Requirements

- A GitHub repository
- A Pushbullet account and access token
- The scripts `gpu_cpu_tracker.py` and `gpu_cpu_lowest_price.py`
- Python 3.11

## Setup

1. Fork this repository. If you want to keep your code private, make the fork private if GitHub allows it for your account and repository.
2. In your repository, open **Settings → Secrets and variables → Actions**.
3. Add a repository secret named `PUSHBULLET_TOKEN` and set its value to your Pushbullet access token.
4. Save the workflow file under `.github/workflows/` and make sure both Python scripts are in the repository root.

**Keep your token secret.** Don’t paste it into the code or commit it to the repository.

## Schedule

The workflow is scheduled to run daily at **08:00 UTC**. You can also start it manually from **Actions → Daily Price Check → Run workflow**.

## How It Works

The workflow installs the required Python packages, then runs:

- `gpu_cpu_tracker.py`
- `gpu_cpu_lowest_price.py`

Both scripts receive the Pushbullet token through the `PUSHBULLET_TOKEN` environment variable.

## Dependencies

The workflow installs these packages automatically:

- `requests`
- `beautifulsoup4`
- `pushbullet.py`

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
