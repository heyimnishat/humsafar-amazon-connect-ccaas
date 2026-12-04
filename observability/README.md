# CloudWatch Monitoring — Humsafar Travels (ap-southeast-1)

I built the `Humsafar-Connect-Observability` dashboard in CloudWatch to monitor voice, queues, chat, email, and Lambda health from one screen.

![CloudWatch Dashboard](../docs/screenshots/cloudwatch-observability.png)

## Dashboard Layout

To keep the charts readable, I put Count metrics on the Left Y-axis and time/percentage units (Seconds, Milliseconds, Percent) on the Right Y-axis. Mixing units on the same axis flattens the smaller numbers.

| Widget | Left Axis (Count) | Right Axis | What I Watch Here |
| :--- | :--- | :--- | :--- |
| 1. Voice & Telephony Health | ConcurrentCalls (Max), CallsPerInterval (Sum), ThrottledCalls (Sum), CallsBreachingConcurrencyQuota (Sum), MissedCalls (Sum), CallRecordingUploadError (Sum) | ConcurrentCallsPercentage (Max, %) | Overall call volume alongside peak concurrency so I catch throttling or quota limits early. |
| 2. Queue Operations & Wait Times | QueueSize (Max) | LongestQueueWaitTime (Max, sec) | Tracks VIP_Gold_Queue, Talk2Agent, Sales Inquiry, and BasicQueue. Using Max catches bad wait-time spikes that Average hides. |
| 3. Flow Errors & WebRTC Voice Quality | ContactFlowErrors (Sum) | ToInstancePacketLossRate (Max, %) | Helps separate IVR flow bugs from agent network or UDP 3478 packet-loss issues. |
| 4. Chat & Email Channel Activity | ConcurrentActiveChats (Max), ConcurrentEmails (Max) | ConcurrentActiveChatsPercentage (Max, %), ConcurrentEmailsPercentage (Max, %) | Tracks digital channel concurrency separately from voice capacity. |
| 5. Backend Lambda Health | Invocations (Sum), Errors (Sum), Throttles (Sum) | Duration (Max, ms) | Watches my three Humsafar Lambda functions against Connect's hard 8-second (8,000 ms) synchronous invoke timeout. |

## Next: CloudWatch Alarms (SNS)

Next I am wiring three alarms to the `Humsafar-Connect-Alerts` SNS topic for email notifications:
- Contact flow errors greater than 0 in a 5-minute window
- Any Lambda error or duration approaching the 8-second Connect limit
- Telephony throttling or sustained queue wait spikes

## Exported Source

- Dashboard JSON: [Humsafar-Connect-Observability.json](Humsafar-Connect-Observability.json) (Instance ID removed for public sharing)
