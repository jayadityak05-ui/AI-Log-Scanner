# AI-Log-Scanner

A Python AI agent that reads SSH authentication logs, investigates suspicious IP addresses and raises alerts.

## How it works

1. Regular expressions pull the IP address and username from each log line.
2. The AI agent chooses which IPs to inspect (`get_lines_for_ip`).
3. If an IP looks dangerous, the agent calls `send_alert`, which prints an alert.
4. It finishes with a summary report.

## Setup

```bash
git clone https://github.com/jayadityak05-ui/AI-Log-Scanner.git
cd AI-Log-Scanner
pip install -r requirements.txt
```

Create a `confidential.toml` file containing your API key:

```toml
GROQ_API_KEY = "your-key-here"
```

## Usage

```bash
python main.py
```

The repo includes `sample.log`, which contains made-up data for testing.

## Sample output

```
Agent is calling: get_lines_for_ip {'address': '203.0.113.45'}
Agent is calling: send_alert {'address': '203.0.113.45', 'reason': '10 consecutive failed SSH login attempts as root, indicating a brute-force attack.'}
ALERT: 203.0.113.45 - 10 consecutive failed SSH login attempts as root, indicating a brute-force attack.
```

## Limitations

- Supports OpenSSH logs with IPv4 addresses only.
- The agent's judgement can vary between runs, so verify alerts before acting.
