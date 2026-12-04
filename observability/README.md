```markdown
# SRE Observability — Humsafar Travels (`ap-southeast-1`)

Single-pane operational visibility for the **Humsafar Travels** Amazon Connect instance via the **`Humsafar-Connect-Observability`** Amazon CloudWatch dashboard.

![Humsafar CloudWatch Observability Dashboard](../docs/screenshots/cloudwatch-observability.png)

## Dashboard Widget Architecture

Every widget standardizes **Count** metrics on the **Left Y-axis** and ratio/latency units (**Percent**, **Seconds**, **Milliseconds**) on the **Right Y-axis** to prevent unit-scale flattening.

| # | Widget Title | Left Y-Axis (`Count`) | Right Y-Axis (`%` / `sec` / `ms`) | Why These Statistics Matter |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Voice & Telephony Health** | `ConcurrentCalls` (`Max`), `CallsPerInterval` (`Sum`), `ThrottledCalls` (`Sum`), `CallsBreachingConcurrencyQuota` (`Sum`), `MissedCalls` (`Sum`), `CallRecordingUploadError` (`Sum`) | `ConcurrentCallsPercentage` (`Max`, `%`) | Tracks total traffic (`Sum`) alongside true concurrency peaks (`Max`) so CPS throttling or quota limits are caught before callers drop. |
| **2** | **Queue Operations & Wait Times** | `QueueSize` (`Max`) | `LongestQueueWaitTime` (`Max`, `sec`) | Monitors `VIP_Gold_Queue`, `Talk2Agent`, `Sales Inquiry`, and `BasicQueue`. `Max` exposes worst-case caller wait spikes hidden by `Average`. |
| **3** | **Flow Errors & WebRTC Voice Quality** | `ContactFlowErrors` (`Sum`) | `ToInstancePacketLossRate` (`Max`, `%`) | Correlates IVR logic failures directly with Agent WebRTC media health (flagging network/UDP 3478 degradation well before the 20% severe loss zone). |
| **4** | **Chat & Email Channel Activity** | `ConcurrentActiveChats` (`Max`), `ConcurrentEmails` (`Max`) | `ConcurrentActiveChatsPercentage` (`Max`, `%`), `ConcurrentEmailsPercentage` (`Max`, `%`) | Separates digital channel concurrency snapshots from voice telephony capacity. |
| **5** | **Backend Lambda Health** | `Invocations` (`Sum`), `Errors` (`Sum`), `Throttles` (`Sum`) | `Duration` (`Max`, `ms`) | Monitors `HumsafarTravels-ChatTranslationProcessor`, `HumsafarValidateVipPin`, and `HumsafarSendPasswordReset` against Amazon Connect's hard **8,000 ms** synchronous Invoke Lambda timeout. |

## Planned Alerting (`Humsafar-Connect-Alerts` SNS Topic)

* **Contact Flow Errors Alarm:** Triggers when `ContactFlowErrors` (`Sum`) exceeds `0` within a 5-minute window.
* **Lambda Execution & Latency Alarm:** Triggers on any Lambda `Errors` or when `Duration` (`Maximum`) approaches the 8-second synchronous Connect invocation ceiling.
* **Queue Wait / Telephony Throttle Alarm:** Triggers on `ThrottledCalls` / `CallsBreachingConcurrencyQuota` spikes or sustained queue wait-time breaches.

## Dashboard Source Export

* Sanitized CloudWatch Dashboard JSON: [`Humsafar-Connect-Observability.json`](Humsafar-Connect-Observability.json) *(with `<INSTANCE_ID>` redacted for public sharing)*.
