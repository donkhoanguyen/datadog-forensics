# Datadog Challenge

## Overview

Use Datadog to implement an innovative, end-to-end observability monitoring strategy for a language model (LLM) application (either new or existing), powered by Vertex AI or Gemini. Stream telemetry from both the LLM and its runtime to Datadog. Define detection rules, and present a clear dashboard showing application health and any essential observability or security signals. When any detection rule is triggered, leverage Datadog to create an actionable item (such as a case, incident, or alert) that contains relevant context for an AI engineer.

You have full access to Datadog—be creative in leveraging the platform and designing your telemetry.

**Bonus:** Join our webinar on December 9th (9:00–9:45am EST) for an extra 30 days of the free trial!

---

## Hard Requirements

- **In-Datadog Application Health View:**  
  Provide a Datadog dashboard showing your app’s health (latency, errors, tokens, cost), SLOs, and actionable items surfaced from your detection rules.
- **Actionable Records:**  
  When a detection rule triggers, create an actionable record inside Datadog (e.g., via Incident or Case Management) with clear contextual information and next steps.
- **Model Hosting:**  
  The application must use Vertex AI or Gemini as the model host.
- **Telemetry Reporting:**  
  Report your application telemetry to Datadog (LLM observability signals, APM, logs, infrastructure metrics, RUM, etc.) using any preferred method (auto-instrumentation, SDKs, API).
- **Detection Rules:**  
  Define at least **three** detection rules (using monitors/SLOs) to evaluate signals and determine when your app needs attention.
- **Dashboard and Signal Status:**  
  Provide a Datadog view showing application health, signals collected, the status of detection rules, and actionable item status from triggered rules.

---

## What to Submit

- **Hosted Application URL**
- **Public GitHub Repo** containing:
  - Approved OSI license
  - Instrumented LLM application
  - README with deployment instructions
  - JSON export of your Datadog config (monitors, SLOs, dashboards, etc.)
  - Name of the Datadog org used
- **Traffic Generator:**  
  A script to generate application interactions and demonstrate detection rules in action.
- **3-Minute Video Walkthrough:**
  - Overview of your observability strategy
  - Rationale behind your detection rules
  - Innovation highlights and challenges faced
- **Evidence of Your Strategy:**
  - Functioning dashboard link/screenshots
  - Criteria/rationale for chosen detection rules
  - Incident example: Screenshots of symptoms, triggers, timeframes, and how actionable items were created

---

## Resources & Support

- **Datadog Trial:** 14 days full access
- **Documentation:** [Datadog Product Docs](https://docs.datadoghq.com/)
- **Learning Center:** Self-enablement for all Datadog products
- **Support:** Datadog Support for Datadog-related questions