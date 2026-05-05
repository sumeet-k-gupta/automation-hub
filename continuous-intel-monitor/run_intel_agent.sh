#!/bin/bash
# Script to run the intelligence agent and log its output
LOG_FILE="/home/garathebot/.hermes/logs/intel_monitor.log"
PYTHON_BIN="/home/garathebot/.herint_research_venv/bin/python"
AGENT_SCRIPT="/home/garathebot/.herint_research_venv/scripts/autonomous_intel_agent.py"

# Ensure output is captured and appended with a timestamp
{
  echo "$(date '+%Y-%m-%d %H:%M:%S') - Running Intelligence Agent Script"
  # Run the script and extract only the JSON report part
  $PYTHON_BIN $AGENT_SCRIPT | sed -n '/---INTELLIGENCE_REPORT_BEGIN---/,/---INTELLIGENCE_REPORT_END---/p'
} >> "$LOG_FILE"
