# Datadog Setup Instructions

This guide explains how to set up Datadog observability for the AI Decision Forensics application.

## Prerequisites

1. Datadog account with API key
2. Datadog agent running (via Docker Compose or standalone)
3. Access to Datadog UI for dashboard and monitor configuration

## Setup Steps

### 1. Configure Datadog Agent

The Datadog agent is included in `docker-compose.yml`. Set these environment variables:

```bash
export DD_API_KEY=your-datadog-api-key
export DD_SITE=datadoghq.com  # or your Datadog site
```

### 2. Import Dashboard

1. Go to Datadog UI → Dashboards → New Dashboard
2. Click "Import Dashboard JSON"
3. Copy contents from `datadog/dashboards/decision-forensics.json`
4. Save the dashboard

Alternatively, use the Datadog API:

```bash
curl -X POST "https://api.datadoghq.com/api/v1/dashboard" \
  -H "Content-Type: application/json" \
  -H "DD-API-KEY: ${DD_API_KEY}" \
  -H "DD-APPLICATION-KEY: ${DD_APPLICATION_KEY}" \
  -d @datadog/dashboards/decision-forensics.json
```

### 3. Create Detection Rules (Monitors)

1. Go to Datadog UI → Monitors → New Monitor
2. For each monitor in `datadog/monitors/detection-rules.json`:
   - Select the appropriate monitor type
   - Paste the query
   - Configure thresholds and notification settings
   - Add tags as specified

Or use the Datadog API:

```bash
# For each monitor in the JSON file
curl -X POST "https://api.datadoghq.com/api/v1/monitor" \
  -H "Content-Type: application/json" \
  -H "DD-API-KEY: ${DD_API_KEY}" \
  -H "DD-APPLICATION-KEY: ${DD_APPLICATION_KEY}" \
  -d @datadog/monitors/detection-rules.json
```

### 4. Configure Incident Management

When monitors trigger, they will create incidents. To include decision context:

1. Set up a webhook integration in Datadog
2. Configure monitors to call the webhook with decision metadata
3. The webhook can enrich incidents with:
   - Recent decision IDs
   - Policy versions in use
   - Links to decision detail pages in the frontend

### 5. Verify Setup

1. Generate some test traffic using `scripts/traffic_generator.py`
2. Check that traces appear in Datadog APM
3. Verify custom metrics (`decision.count`, `decision.confidence`) are being emitted
4. Confirm dashboard widgets show data
5. Test monitor alerts by temporarily lowering thresholds

## Key Metrics

- `trace.loan_decision` - APM trace for each decision
- `decision.count` - Counter for decisions (tagged by outcome)
- `decision.confidence` - Gauge for decision confidence
- `decision.replay.count` - Counter for replay operations

## Tags

All metrics and traces include:
- `service:decision-forensics`
- `outcome:approve` or `outcome:deny`
- `policy_version:<version>`
- `model:gemini-1.5-pro`

## Troubleshooting

- **No traces appearing**: Check DD_AGENT_HOST and DD_AGENT_PORT in backend environment
- **Metrics not showing**: Verify statsd is enabled in ddtrace configuration
- **Dashboard empty**: Ensure traffic is being generated and traces are flowing

