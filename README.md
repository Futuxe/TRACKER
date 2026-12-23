# Price cheker        

Gpu-cpu phone notify when prices drop to desire one's trought Pushbullet

## Installation  



  ```bash
  Fork >> PRIVATE >> forkedrepo.
  
  ```
 ```bash
 name: Daily Price Check

on:
  schedule:
    - cron: '0 8 * * *'  # Codziennie o 8:00 UTC
  workflow_dispatch:

jobs:
  tracker:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: 3.11
      - name: Install dependencies
        run: pip install requests beautifulsoup4 pushbullet.py
      - name: Run tracker
        env:
          PUSHBULLET_TOKEN: ${{ secrets.PUSHBULLET_TOKEN }}
        run: python gpu_cpu_tracker.py

  lowest-price-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: 3.11
      - name: Install dependencies
        run: pip install requests beautifulsoup4 pushbullet.py
      - name: Run lowest price check
        env:
          PUSHBULLET_TOKEN: ${{ secrets.PUSHBULLET_TOKEN }}
        run: python gpu_cpu_lowest_price.py
  
 ```
# change token's
```python
PUSHBULLET_TOKEN=
```
## Usage

```js
import { doThing } from 'project-name'

doThing('hello')
// => 'HELLO'
```

## License
MIT
