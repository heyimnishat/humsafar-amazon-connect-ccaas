# Humsafar Travels — Enterprise Omnichannel Amazon Connect CCaaS

![AWS Region](https://img.shields.io/badge/AWS%20Region-ap--southeast--1%20(Singapore)-orange?logo=amazonaws)
![Amazon Connect](https://img.shields.io/badge/Service-Amazon%20Connect-232F3E?logo=amazonaws)
![Amazon Lex V2](https://img.shields.io/badge/Bot-Amazon%20Lex%20V2-0073BB)
![Amazon CloudWatch](https://img.shields.io/badge/Observability-CloudWatch%20Dashboard-FF4F8B?logo=amazoncloudwatch)
![Status](https://img.shields.io/badge/Status-Active%20Build-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)

An end-to-end, production-style omnichannel contact center built on **Amazon Connect (`ap-southeast-1`)** using a modular **Thin Orchestrator** design. It integrates PSTN Voice IVR, hosted WebRTC calling, real-time multilingual chat translation, Generative AI Knowledge Base (S3 + KMS), International Queued Callbacks, inbound Email, post-call CSAT analytics, and single-pane CloudWatch SRE observability.

> **Live Demo (24/7):** [Try the Chat & WebRTC Widget on my Cloud Resume Portfolio](https://heyimnishat.github.io/aws-cloud-resume-portfolio/)

---

## High-Level Architecture

![Humsafar Travels Omnichannel Amazon Connect Architecture](docs/architecture/live-architecture.png)

---

## Test It Yourself (30 Seconds)

* **AI Chat + Real-Time Multilingual Translation (Free, 24/7):**
  1. Open [heyimnishat.github.io/aws-cloud-resume-portfolio](https://heyimnishat.github.io/aws-cloud-resume-portfolio/) and click the bottom-right Communications Widget.
  2. Ask any question about Nishat's AWS/CCaaS background in **English, Hindi, Urdu, French, or Arabic** (e.g., *"What AWS skills does Nishat have?"*).
  3. Test intent routing by typing **`password reset`**, **`sales inquiry`**, or **`talk to an agent`**.
* **Multilingual PSTN Voice IVR:** Dial **`+1 825-402-8327`** *(international call rates may apply)*.
  * Press **`1`** (English — Polly `Joanna` + Lex V2), **`2`** (French — Polly `Lea` + Lex V2), or **`3`** (Gulf Arabic — Polly `Hala` + DTMF menu).
  * Test VIP fast-track routing with PIN **`1111`** or **`2468`**, or press **`#`** to continue as a standard caller.

---

## Modular Architecture & Implemented Components

| Layer | Components Built | Key Capabilities |
| :--- | :--- | :--- |
| **Entry Channels** | PSTN DID, Hosted Communications Widget (Chat + WebRTC Voice), Inbound Email | Unified Agent Workspace (CCP) routing with message receipts enabled |
| **Thin Orchestrator** | `Humsafar_MainFlow_v2` (12 blocks) | Detects `$.Channel` (`CHAT` vs `VOICE`), checks Hours of Operation (`BCS_HOO`), and delegates logic cleanly |
| **Reusable Flow Modules** | `Humsafar_Mod_ChatInit`, `Humsafar_Mod_VoiceLangInit`, `Humsafar_Mod_VIPCheck` | Encapsulates in-flight chat translation, Touchtone Buffering + EN/FR/AR voice setup, Contact Lens, Survey hook, and Lambda VIP PIN validation with `Return` handback |
| **Sub-Flows & Self-Service** | `Humsafar_VIP_Routing_SubFlow`, `Humsafar_LexRouter_SubFlow`, `Humsafar_SubMenu_PWDReset`, `Humsafar_CustomerQueueFlow`, `Humsafar_PostCallSurvey`, `Humsafar_EmailFlow` | `HumsafarTravelsBot` (`en_US`, `fr_FR`) + Connect AI Agent (S3 + KMS KB), Arabic DTMF fallback, fail-open escalation to `Talk2Agent`, and interruptible E.164 International Queued Callbacks |
| **Serverless Backend** | `HumsafarTravels-ChatTranslationProcessor`, `HumsafarValidateVipPin`, `HumsafarSendPasswordReset` | Real-time chat translation (`UpdateContactMediaProcessing`), dynamic VIP lookup, and automated password reset handling |
| **SRE Observability** | `Humsafar-Connect-Observability` ([details](observability/README.md)) | 5-widget dual-axis CloudWatch dashboard tracking telephony capacity, queue wait times, flow errors, WebRTC packet loss, chat/email concurrency, and Lambda duration |

---

## CloudWatch Observability Snapshot

![Humsafar CloudWatch Observability Dashboard](docs/screenshots/cloudwatch-observability.png)

Full widget definitions, `Sum` vs `Maximum` statistic choices, and dual Y-axis design notes are documented in [`observability/README.md`](observability/README.md).

---

## Key Engineering Lessons Learned

* **Thin Orchestrator vs. Monolithic Flows:** Splitting shared initialization into **Flow Modules** (`Invoke module` + `Return`) and end-of-journey logic into **Sub-Flows** (`Transfer to flow`) reduced the main entry flow to 12 blocks and made changes safer to test independently.
* **Regional Multilingual Workaround (`ap-southeast-1`):** Because Gulf Arabic (`ar-AE`) is not natively supported in Lex V2 in Singapore, pairing Amazon Polly's neural voice (`Hala`) with a localized DTMF menu delivered full 3-language voice coverage without cross-region latency.
* **Fail-Closed Translation vs. Fail-Open Escalation:** `UpdateContactMediaProcessing` runs strictly on the `CHAT` branch (`DeliverUnprocessedMessages: False`) to prevent `Channel mismatch` errors on Voice and avoid leaking untranslated text, while VIP Lambda and AI Agent errors route fail-open to standard queuing/`Talk2Agent` so customers are never dropped.
* **S3 CORS for Email Bodies:** Agent Workspace fetches email message bodies directly from S3 even with attachments disabled, requiring an explicit CORS policy on the Connect email bucket.
* **Dual-Axis CloudWatch Monitoring:** Separating event counters (`Sum` on Left Y-axis) from capacity percentages, queue wait seconds, and Lambda latency (`Maximum` on Right Y-axis) prevents scale distortion and highlights outliers against Connect's 8-second synchronous Lambda limit.

---

## Repository Structure

```text
humsafar-amazon-connect-ccaas/
├── docs/
│   ├── architecture/          # Master v2 architecture diagram (live-architecture.png)
│   └── screenshots/           # Flow Designer canvas & CloudWatch dashboard screenshots
├── flows/
│   ├── main/                  # Sanitized Thin Orchestrator (Humsafar_MainFlow_v2.json)
│   ├── modules/               # Sanitized Flow Modules (ChatInit, VoiceLangInit, VIPCheck)
│   └── subflows/              # Sanitized Sub-Flows (VIP, LexRouter, Queue/Callback, Survey, Email)
├── lambda/                    # Python source code for Translation, VIP PIN & Password Reset
├── lex/                       # HumsafarTravelsBot locale & intent configuration
├── observability/             # CloudWatch dashboard JSON & SRE monitoring documentation
├── ai-prompts/                # Customized SelfServiceAnswerGeneration YAML prompt
├── terraform/                 # Upcoming Infrastructure-as-Code & CI/CD rebuild
├── LICENSE
└── README.md
```

> **Security Note:** All exported Contact Flow and CloudWatch JSON files in this repository use `<AWS_ACCOUNT_ID>` and `<INSTANCE_ID>` placeholders instead of real AWS IDs.

## Roadmap

- [x] Thin Orchestrator refactor (`Humsafar_MainFlow_v2`) with 3 Flow Modules and dedicated Sub-Flows
- [x] Multilingual Voice IVR (English & French via Lex V2; Gulf Arabic via Polly `Hala` + DTMF) with Touchtone Buffering
- [x] Real-time multilingual Chat translation Lambda + Generative AI Knowledge Base (S3 + KMS)
- [x] International E.164 Queued Callback (`Humsafar_CustomerQueueFlow`)
- [x] Hosted Communications Widget (Chat + WebRTC Voice) and Inbound Email channel
- [x] CloudWatch Observability Dashboard (`Humsafar-Connect-Observability`)
- [ ] Add 3 CloudWatch Alarms with SNS email alerts (`Humsafar-Connect-Alerts`)
- [ ] Configure Contact Lens QA Evaluation Form and custom vocabulary
- [ ] Upload sanitized sub-flows, Lambda code, Lex V2 exports, and AI prompt YAML
- [ ] Rebuild the full stack using Terraform & CI/CD

## Connect With Me

- Portfolio: [heyimnishat.github.io/aws-cloud-resume-portfolio](https://heyimnishat.github.io/aws-cloud-resume-portfolio/)
- Author: Mohammad Nishat
