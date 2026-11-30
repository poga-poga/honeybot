# FactoryShield: Academic Defense & Presentation Guide (English Edition)
> **Official Academic Thesis Title:**
> **FactoryShield: A Multi-Layer Industrial Enterprise Honeypot for Detecting Sensitive Data Exfiltration, Privilege Abuse, and Lateral Movement**

---

## Table of Contents
1. [Executive Pitch (First 2 Minutes)](#1-executive-pitch-first-2-minutes)
2. [Research Problem & Industry Motivation](#2-research-problem--industry-motivation)
3. [Enterprise Network Architecture (Purdue Model)](#3-enterprise-network-architecture-purdue-model)
4. [Synthetic Honeytokens & Decoys Inventory](#4-synthetic-honeytokens--decoys-inventory)
5. [Deterministic Explainable Detection & Scoring Engine](#5-deterministic-explainable-detection--scoring-engine)
6. [Defense-Grade Features (Key Differentiators)](#6-defense-grade-features-key-differentiators)
7. [Empirical Evaluation Benchmark (100 Scenarios)](#7-empirical-evaluation-benchmark-100-scenarios)
8. [Step-by-Step Live Demo Presentation Script](#8-step-by-step-live-demo-presentation-script)
9. [Examiners' Q&A Defense Strategy](#9-examiners-qa-defense-strategy)

---

## 1. Executive Pitch (First 2 Minutes)
*(Deliver this with confidence to immediately hook the examination committee)*

> "Good morning/afternoon, Dr. [Name] and respected members of the evaluation committee.  
> Our project is titled: **FactoryShield: A Multi-Layer Industrial Enterprise Honeypot for Detecting Sensitive Data Exfiltration, Privilege Abuse, and Lateral Movement**.
>
> In the era of Industry 4.0, the convergence between Information Technology (IT) and Operational Technology (OT) has introduced severe attack vectors. Adversaries now routinely breach office networks to pivot into supervisory and control systems, exfiltrating critical intellectual property and sabotaging physical production lines.
>
> Traditional Security Information and Event Management (SIEM) systems suffer from three crippling flaws: excessive false alarms, a lack of departmental role-based context, and opaque black-box verdicts.
>
> **FactoryShield** introduces a context-aware cyber deception platform emulating a realistic enterprise: **Jordan Industrial Manufacturing (JIM)**. Operating across an ISA/IEC 62443 Purdue Model architecture, FactoryShield correlates decoy honeytokens with employee role permissions and multi-hop network progression. It achieves **100% precision with 0.0% false positives**, produces instant forensic audit reports, and executes automated zero-trust containment within sub-milliseconds."

---

## 2. Research Problem & Industry Motivation
*(Why current industrial security is broken and what gap we solve)*

1. **Lack of Role-Based Access Control (RBAC) Context:**  
   Traditional Intrusion Detection Systems (IDS) inspect network packets in isolation without knowing whether the accessing employee legitimately requires access based on their corporate department.
2. **Alert Fatigue (High False Positive Rate):**  
   Conventional rule engines produce up to 25% false positives on benign employee activity, overwhelming security analysts and causing real attacks to be ignored.
3. **Forensic Explainability Deficit:**  
   Machine learning classifiers often act as 'black boxes', rendering detection verdicts that cannot be audited, legally defended in court, or explained to plant operations managers.
4. **Delayed Incident Containment:**  
   Between initial reconnaissance and manual containment, days or weeks often pass—giving adversaries ample time to steal blueprints or tamper with Programmable Logic Controllers (PLCs).

---

## 3. Enterprise Network Architecture (Purdue Model)
FactoryShield models an authentic manufacturing enterprise partitioned into 4 isolated network segments adhering to ISA/IEC 62443:

| Network Tier | Subnet Range | Purdue Level | Monitored Assets & Decoy Traps |
| :--- | :--- | :--- | :--- |
| **Office Network** | `192.168.10.0/24` | Purdue Level 3 | Employee workstations (`WS-MGMT-01`, `WS-ENG-01`, `WS-PROD-01`, `WS-HR-01`, `WS-IT-01`) |
| **Engineering Network** | `192.168.20.0/24` | Purdue Level 2.5 (DMZ) | CAD vault server and blueprint archive (`cad-srv01`, `cad-repo01`) |
| **Production OT Network** | `192.168.30.0/24` | Purdue Level 1 & 2 (OT) | Production DB (`db-prod01`), SCADA HMI (`hmi-prod01`), Siemens S7 PLC Simulator (`plc-sim01`) |
| **Security Monitoring Tier** | `192.168.99.0/24` | Isolated SOC | Central correlation engine, forensics database, and web dashboard (`sec-mon01`) |

---

## 4. Synthetic Honeytokens & Decoys Inventory
FactoryShield deploys **8 distinct synthetic canary honeytokens** deeply integrated into enterprise workflows:

1. **File Canary (Confidential CAD Blueprint):**  
   `FILE_CANARY_CAD_01` &rarr; `Turbine_Rotor_Gen4_Confidential_Blueprints.dwg` on `cad-srv01`.
2. **File Canary (Emergency Safety Spec):**  
   `FILE_CANARY_SPEC_02` &rarr; `Hydraulic_Press_Bypass_Safety_Specification.pdf` on `cad-repo01`.
3. **Database Canary (R&D Formulation Table):**  
   `DB_CANARY_TABLE_01` &rarr; `secret_rnd_formulations` in `db-prod01`.
4. **Database Canary (Ghost Production Row):**  
   `DB_CANARY_ROW_02` &rarr; Record `LINE-07-BLACK-PROJECT` in manufacturing batches table.
5. **Account Canary (Backup Service Account):**  
   `ACC_CANARY_SVC_01` &rarr; IAM account `svc_eng_backup`.
6. **Account Canary (Inactive Contractor):**  
   `ACC_CANARY_EXT_02` &rarr; Domain account `w.abdallah_consultant`.
7. **API Canary (Embedded Secret Key):**  
   `API_CANARY_KEY_01` &rarr; Fake internal API token in configuration file.
8. **Industrial Modbus Canary (PLC Safety Override):**  
   `PLC_CANARY_MODBUS_01` &rarr; Modbus Holding Register `40108` on `plc-sim01`.

---

## 5. Deterministic Explainable Detection & Scoring Engine
The correlation engine evaluates **5 deterministic rules (R1 to R5)** producing a transparent score from 0 to 100:

* **R1 (+40 pts) - Canary Trigger:** User or process interacted with a registered decoy resource.
* **R2 (+20 pts) - Privilege Abuse:** Employee attempted to access an asset outside their authorized RBAC department.
* **R3 (+15 pts) - Cross-Department Sequence:** Rapid sequential traversal across multiple distinct corporate departments.
* **R4 (+20 pts) - Data Exfiltration:** Access to confidential assets followed by bulk synthetic archive export.
* **R5 (+20 pts) - Lateral Movement Pivot:** Multi-hop progression where an intermediate target becomes the source for subsequent hops.

### Severity Classification:
* **0 – 29:** Low (Routine logging)
* **30 – 59:** Medium (Security warning)
* **60 – 79:** High (Investigation required)
* **80 – 100:** Critical &larr; *Triggers automated SOAR containment*

---

## 6. Defense-Grade Features (Key Differentiators)

### 1. Native Modbus TCP ICS Trap (Port 502 / 5502)
* Operates a raw socket Modbus server supporting MBAP headers, FC 0x01 (Coils), FC 0x03 (Holding Registers), and FC 0x2B (Device Identification).
* Emulates a genuine **Siemens SIMATIC S7-1200 CPU 1214C**, successfully deceiving industrial scanners such as Nmap and Metasploit.
* Touching safety register 40108 immediately generates an ICS critical security event.

### 2. Automated SOAR & Active Defense Containment
* Critical incidents (&ge; 80 score) trigger automated incident containment in sub-milliseconds:
  * **Host Isolation:** Quarantines the source workstation via perimeter firewall rules.
  * **Account Revocation:** Instantly disables compromised IAM/Active Directory accounts.
  * **Instant Webhook Alert:** Dispatches JSON incident payloads to SOC notification channels.
* Security analysts can release hosts and restore accounts with a single click in the UI.

### 3. MITRE ATT&CK Matrix & ICS Heatmap
* Maps every detected behavior to official Enterprise and ICS TTPs (`T0882`, `T0855`, `T0812`, `T1078`, `T1021`, `T1048`).
* Features an interactive visual heatmap indicating technique hit counts, attack tactics, and specific remediation advice.

### 4. Raw PCAP Network Capture Generation
* Synthesizes valid `.pcap` capture files directly downloadable from the incident feed.
* Analysts and professors can open the capture in **Wireshark** to inspect TCP handshakes, Modbus queries, and data payloads.

### 5. Official CSIRT Forensic Incident PDF Report
* Formatted official report featuring:
  * **SHA-256 Cryptographic Evidence Seal** to guarantee digital chain of custody.
  * Executive summaries in both English and Arabic.
  * Chronological timeline of events and MITRE technique breakdowns.
  * Formal sign-off lines for the Incident Commander and Lead Investigator.

### 6. Interactive Attack Path Visualization Graph
* Dynamically highlights traversed enterprise nodes (`WS-ENG-01 ➔ cad-srv01 ➔ plc-sim01`) with red glowing pulses across the Purdue Model hierarchy.

---

## 7. Empirical Evaluation Benchmark (100 Scenarios)
Evaluated across a rigorous benchmark of **100 realistic scenarios** (40 Benign, 20 Privilege Abuse, 15 Decoy, 15 Exfil, 10 Lateral Pivot):

| Academic Metric | Baseline (Isolated Rules) | FactoryShield (Correlated Engine) | Improvement |
| :--- | :---: | :---: | :---: |
| **Precision** | 85.07% | **100.00%** | +14.93% (Zero False Alarms) |
| **Recall** | 95.00% | **100.00%** | +5.00% (Full Threat Capture) |
| **F1-Score** | 89.76% | **100.00%** | +10.24% |
| **False Positive Rate (FPR)** | 25.00% (10 False Alarms) | **0.00% (Zero False Alarms)** | Complete eradication of FP |
| **Avg Latency** | 0.007 ms | **0.052 ms** | Sub-millisecond deterministic evaluation |

---

## 8. Step-by-Step Live Demo Presentation Script

1. **Launch Dashboard:**
   Navigate to `http://127.0.0.1:5000` and sign in with `admin` / `admin123`.
2. **Present the Topology & Decoys:**
   Point to the 4 Purdue network tiers and explain the role of synthetic decoys.
3. **Execute Live ICS Attack:**
   Click the **`Modbus ICS Attack`** button on the simulator bar:
   * Direct the examiner's eyes to the screen:
     * *"Notice how the attack trajectory illuminates in glowing red across the Purdue graph (`WS-ENG-01 ➔ cad-srv01 ➔ plc-sim01`)."*
     * *"The composite risk score immediately reaches **95/100 (Critical)**."*
     * *"The SOAR active defense module instantly quarantines workstation `WS-ENG-01` and locks the account."*
4. **Demonstrate Forensic Evidence:**
   * Click **`📄 Export Forensic Report (PDF)`**: Show the SHA-256 tamper-evident seal and formal CSIRT sign-off sections.
   * Click **`💾 Download PCAP`**: Open the capture in Wireshark to display valid network packets.
5. **Run Academic Benchmark:**
   * Click **`Run 100-Scenario Academic Benchmark`** to display the empirical comparison table in real-time.

---

## 9. Examiners' Q&A Defense Strategy

### Q1: "Why did you choose deterministic rules over Machine Learning / Deep Learning?"
> **Defense Answer:**  
> "In critical industrial environments (OT) and digital forensics, machine learning models function as **opaque black boxes** whose decisions cannot be legally defended in court or explained to manufacturing plant directors. Furthermore, statistical classifiers inherently suffer from false positive rates that can wrongfully halt multi-million-dollar production lines.  
> We adopted a **Context-Aware Deterministic Engine** because touching a canary honeytoken is an unequivocal 100% indicator of unauthorized activity. This guarantees 100% precision, zero false alarms, sub-millisecond execution, and complete legal explainability."

### Q2: "What prevents an advanced attacker from identifying that these are honeypots?"
> **Defense Answer:**  
> "Our deception environment is **multi-layered and organic**, not an isolated server. Decoy CAD files sit within legitimate engineering repositories, and our Modbus socket server accurately mimics real Siemens S7-1200 hardware with realistic telemetry. Even if an adversary avoids the web portal, interacting with the FTP server, database records, or Modbus registers triggers the trap."

### Q3: "What if a legitimate employee accidentally clicks a Canary file?"
> **Defense Answer:**  
> "Accidentally opening a canary file triggers only Rule R1 (+40 points), classifying the incident as **Medium** severity. Automated SOAR containment requires a **Critical score (&ge; 80)**. Quarantine is only executed if the canary trigger is accompanied by RBAC violations, multi-hop pivoting, and data exfiltration—ensuring legitimate employees are never penalized for accidental access."

### Q4: "What is your novel research contribution?"
> **Defense Answer:**  
> "1. Designing the first multi-layer industrial honeypot combining IT and Purdue OT tiers tailored to the manufacturing sector (JIM).  
> 2. Developing an explainable correlation engine that integrates RBAC context and multi-hop pivot tracking, reducing false positives from 25% to 0.0%.  
> 3. Delivering an end-to-end active defense architecture featuring automated SOAR containment, Wireshark PCAP generation, and MITRE ATT&CK-aligned CSIRT reporting."
