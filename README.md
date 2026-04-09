# Forex Tracker

A simple Python script to fetch the latest FX rates from the Forex Rates API.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/psmi/fx-tracker.git
   ```
2. Navigate to the project directory:
   ```bash
   cd fx-tracker
   ```
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:
   ```bash
   source .venv/bin/activate
   ```
5. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Run the script:
   ```bash
   python main.py
   ```

## Usage

To use the script, you need to set the `FX_API_KEY` environment variable to your Forex Rates API key. You can do this by creating a `.env` file in the project directory and adding the following line:
https://forexrateapi.com

```bash
FX_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual API key.
