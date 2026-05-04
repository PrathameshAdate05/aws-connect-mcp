# AWS Connect MCP Server

MCP server that gives AI agents native access to Amazon Connect — query queues, agents, contact flows, real-time metrics, call recordings, and historical reports.

## Tools

| Tool | Description |
|------|-------------|
| `get_queue_metrics` | Real-time queue depth, agents available, oldest contact age |
| `list_contact_flows` | Fetch all IVR/routing flows in the instance |
| `get_agent_status` | Agent availability and current state |
| `search_contacts` | Find contacts by phone number, ID, or time range |
| `get_contact_transcript` | Fetch chat/call transcript by contact ID |
| `update_routing_profile` | Reassign agent queues dynamically |
| `trigger_contact_flow` | Invoke outbound contact flow via API |
| `get_historical_metrics` | SLA, handle time, abandon rate by time range & queue |

## Setup

```bash
# Clone and install
git clone <repo-url>
cd aws-connect-mcp
pip install -e ".[dev]"

# Configure
cp .env.example .env
# Edit .env with your AWS credentials and Connect instance ID

# Run
aws-connect-mcp
```

The server starts on `http://0.0.0.0:8000` with streamable HTTP transport.

## AWS IAM Permissions

The IAM role/user needs these Connect permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "connect:GetCurrentMetricData",
        "connect:GetMetricData",
        "connect:ListContactFlows",
        "connect:DescribeUser",
        "connect:DescribeContact",
        "connect:SearchContacts",
        "connect:GetTranscript",
        "connect:ListRealtimeContactAnalysisSegments",
        "connect:UpdateRoutingProfileName",
        "connect:UpdateRoutingProfileDefaultOutboundQueue",
        "connect:AssociateRoutingProfileQueues",
        "connect:StartOutboundVoiceContact"
      ],
      "Resource": "arn:aws:connect:*:*:instance/YOUR_INSTANCE_ID/*"
    }
  ]
}
```

## MCP Client Configuration

Add to your MCP client config (e.g. Claude Desktop):

```json
{
  "mcpServers": {
    "aws-connect": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

## Development

```bash
pip install -e ".[dev]"
ruff check .
pytest
```

## License

MIT
