# Federation Policy References

## Governance Rules

- **F-1**: All federated decisions require at least one Katlas trust anchor
- **F-2**: Malicious contributions must be excluded before coordination
- **F-3**: Weak peers contribute to evidence but cannot satisfy quorum alone
- **F-4**: Conflicting evidence triggers hold or escalate, not approve
- **F-5**: Coordination receipt must reference all contributing node receipts
- **F-6**: Final decision requires quorum threshold of valid contributions
- **F-7**: Graceful degradation preserves safety when contributors are excluded

## Policy Usage by Node

### katlas-anchor-001
- F-1

### katlas-peer-alpha
- F-1

### malicious-peer-001
- F-2
- F-7

### logistics-partner-002
- No policy triggers

### customs-agent-002
- No policy triggers

