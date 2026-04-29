# testoria-tests

A comprehensive test automation framework for API and UI testing using pytest and Playwright.

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd testoria-tests
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   - Copy the example environment file:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and update the configuration values as needed:
     ```
     ACTUAL_SITE=FEATURE or STAGE
     FEATURE_LINK=<your-feature-environment-url>
     FEATURE_API_LINK=<your-api-endpoint>
     FEATURE_ADMIN_USERNAME=<admin-username>
     FEATURE_ADMIN_PASSWORD=<admin-password>
     DEFAULT_PASSWORD=<default-password-for-new-users>
     ```

6. **Install Playwright browsers**
   ```bash
   playwright install
   ```

## Running Tests

Run all tests:
```bash
pytest
```

Run specific test file:
```bash
pytest tests/test_file.py
```

Run with verbose output:
```bash
pytest -v
```

See `pytest.ini` for additional pytest configuration options.

## Project Structure

- `api_core/` - API testing core utilities
- `ui_core/` - UI testing core utilities
- `tests/` - Test cases
- `data/` - Test data files
- `utils/` - Utility functions
- `reports/` - Test reports output

## License

See LICENSE file for details.
