// High-fidelity fallback forensic dataset matching UniForensic v2 simulation output

export const FALLBACK_FORENSIC_DATA = {
  stats: {
    case_id: "CASE-2026-X99",
    case_title: "Multi-Device Cross-Border Financial Fraud & Extortion",
    triage_confidence: 0.942,
    total_artifacts: 10,
    recovered_count: 1,
    original_count: 9,
    links_count: 9,
    event_chains_count: 1,
    faithfulness_score: 0.774,
    evidence_precision: 0.960,
    evidence_recall: 0.960,
    roc_auc: 0.532,
    max_attack_advantage: 0.100,
    chain_verified: true,
  },
  shap_importance: {
    network_exfiltration_mb: 0.384,
    tor_browser_executions: 0.312,
    threatening_keywords_count: 0.285,
    crypto_mixer_access: 0.241,
    suspicious_ip_connections: 0.198,
    encrypted_zip_creations: 0.165,
    powershell_obfuscated_cmds: 0.142,
    usb_insertion_anomalies: 0.098
  },
  local_shap_breakdown: [
    {
      department: "Fraud Division",
      importance: {
        network_exfiltration_mb: 0.420,
        crypto_mixer_access: 0.390,
        suspicious_ip_connections: 0.210,
        tor_browser_executions: 0.180
      }
    },
    {
      department: "Harassment Taskforce",
      importance: {
        threatening_keywords_count: 0.490,
        encrypted_zip_creations: 0.190,
        network_exfiltration_mb: 0.150,
        suspicious_ip_connections: 0.120
      }
    },
    {
      department: "Cybercrime Unit",
      importance: {
        tor_browser_executions: 0.450,
        powershell_obfuscated_cmds: 0.380,
        network_exfiltration_mb: 0.340,
        usb_insertion_anomalies: 0.220
      }
    }
  ],
  explanation_text: "UniForensic Federated AI prioritized CASE-2026-X99 as FINANCIAL FRAUD with 94.2% confidence. Primary investigative drivers are high-volume encrypted outbound transfer (Network Exfiltration MB), execution of unauthorized anonymization services (Tor Browser Executions), and explicit extortion language (Threatening Keywords Count).",
  artifacts: [
    {
      artifact_id: "art_and_001",
      source_device: { device_type: "ANDROID", os_version: "Android 14", device_id: "PIXEL7-PRO-8891" },
      artifact_type: "SMS_MESSAGE",
      timestamp: "2026-10-16T14:32:00Z",
      content: "Urgent: Transfer $50,000 in BTC to 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa by midnight or private files leak.",
      entities: { "BTC_WALLET": ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"], "PHONE_NUMBER": ["+1-555-019-2834"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "8f4e2b19c83a71b4092d6e3f4a8b7c91e0d2f3a4b5c6d7e8f90123456789abcd"
    },
    {
      artifact_id: "art_and_002",
      source_device: { device_type: "ANDROID", os_version: "Android 14", device_id: "PIXEL7-PRO-8891" },
      artifact_type: "CALL_LOG",
      timestamp: "2026-10-16T14:35:12Z",
      content: "Outgoing encrypted call duration 3m 42s to unknown burner +1-555-019-2834",
      entities: { "PHONE_NUMBER": ["+1-555-019-2834"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "2c7d9a1f8e3b4a5c6d7e8f90123456789abcdef0123456789abcdef01234567"
    },
    {
      artifact_id: "art_and_003_rec",
      source_device: { device_type: "ANDROID", os_version: "Android 14", device_id: "PIXEL7-PRO-8891" },
      artifact_type: "SLACK_SPACE_RECORD",
      timestamp: "2026-10-16T14:41:20Z",
      content: "[CARVED SLACK SPACE] Recovered deleted SQLite record: '+15559876543 Recovered secret transaction note: BTC confirmed 0.85 BTC to shadow wallet'",
      entities: { "PHONE_NUMBER": ["+1-555-987-6543"], "BTC_AMOUNT": ["0.85 BTC"] },
      is_recovered: true,
      confidence_score: 0.94,
      uncertainty_score: 0.08,
      reliability_score: 0.865,
      integrity_hash: "a1b2c3d4e5f60718293a4b5c6d7e8f90123456789abcdef0123456789abcdef0"
    },
    {
      artifact_id: "art_win_001",
      source_device: { device_type: "WINDOWS", os_version: "Windows 11 Pro", device_id: "WIN-WORKSTATION-X" },
      artifact_type: "BROWSER_HISTORY",
      timestamp: "2026-10-16T14:48:00Z",
      content: "Edge Navigation: https://blockchain.com/btc/address/1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa - Query transaction balance",
      entities: { "BTC_WALLET": ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"], "URL": ["https://blockchain.com"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "f9e8d7c6b5a43210fedcba9876543210abcdef0123456789abcdef0123456789"
    },
    {
      artifact_id: "art_win_002",
      source_device: { device_type: "WINDOWS", os_version: "Windows 11 Pro", device_id: "WIN-WORKSTATION-X" },
      artifact_type: "EVENT_LOG",
      timestamp: "2026-10-16T14:52:10Z",
      content: "Security Event 4688: Process Creation: C:\\Program Files\\Tor Browser\\Browser\\firefox.exe initiated with proxy 198.51.100.42",
      entities: { "IP_ADDRESS": ["198.51.100.42"], "PROCESS": ["firefox.exe"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "7b8c9d0e1f2a3b4c5d6e7f8091a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f901"
    },
    {
      artifact_id: "art_win_003",
      source_device: { device_type: "WINDOWS", os_version: "Windows 11 Pro", device_id: "WIN-WORKSTATION-X" },
      artifact_type: "NETWORK_EXFIL",
      timestamp: "2026-10-16T15:05:00Z",
      content: "Outbound TLS tunnel exfiltration: 1.84 GB transferred to remote host 203.0.113.88 port 443",
      entities: { "IP_ADDRESS": ["203.0.113.88"], "BYTES_EXFILTRATED": ["1.84 GB"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8091a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6"
    },
    {
      artifact_id: "art_iot_001",
      source_device: { device_type: "ALEXA_IOT", os_version: "Echo Dot 5th Gen", device_id: "ECHO-SMART-LIVING" },
      artifact_type: "VOICE_TRANSCRIPT",
      timestamp: "2026-10-16T15:08:44Z",
      content: "Alexa, play white noise in the office and disable microphone until tomorrow morning.",
      entities: { "COMMAND": ["disable microphone", "play white noise"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "11223344556677889900aabbccddeeff00112233445566778899aabbccddeeff"
    },
    {
      artifact_id: "art_iot_002",
      source_device: { device_type: "ALEXA_IOT", os_version: "Echo Dot 5th Gen", device_id: "ECHO-SMART-LIVING" },
      artifact_type: "DEVICE_PRESENCE",
      timestamp: "2026-10-16T15:15:30Z",
      content: "Smart lock unlocked from interior keypad; front motion sensor triggered by user exiting premise.",
      entities: { "SENSOR": ["smart_lock", "front_motion"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "a9b8c7d6e5f4a3b2c1d0e9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c3d2e1f0a9b8"
    },
    {
      artifact_id: "art_iot_003",
      source_device: { device_type: "ALEXA_IOT", os_version: "Echo Dot 5th Gen", device_id: "ECHO-SMART-LIVING" },
      artifact_type: "NETWORK_BEACON",
      timestamp: "2026-10-16T15:20:00Z",
      content: "IoT gateway heartbeat ping to cloud router 198.51.100.1; Wi-Fi client Pixel 7 disconnected.",
      entities: { "IP_ADDRESS": ["198.51.100.1"], "MAC": ["34:7E:5C:88:99:AA"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100"
    },
    {
      artifact_id: "art_and_004",
      source_device: { device_type: "ANDROID", os_version: "Android 14", device_id: "PIXEL7-PRO-8891" },
      artifact_type: "GEOLOCATION_GPS",
      timestamp: "2026-10-16T15:35:10Z",
      content: "Cell Tower Handover: Cell ID #404-45-12908, Latitude: 37.7749 N, Longitude: -122.4194 W (San Francisco, CA)",
      entities: { "LOCATION": ["San Francisco, CA"], "CELL_ID": ["404-45-12908"] },
      is_recovered: false,
      confidence_score: 1.0,
      integrity_hash: "5566778899aabbccddeeff00112233445566778899aabbccddeeff0011223344"
    }
  ],
  timeline_data: {
    events: [
      { timestamp: "2026-10-16T14:32:00Z", device_type: "ANDROID", artifact_type: "SMS_MESSAGE", artifact_id: "art_and_001", content_summary: "Extortion BTC ransom demand", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T14:35:12Z", device_type: "ANDROID", artifact_type: "CALL_LOG", artifact_id: "art_and_002", content_summary: "Encrypted call to burner phone", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T14:41:20Z", device_type: "ANDROID", artifact_type: "SLACK_SPACE_RECORD", artifact_id: "art_and_003_rec", content_summary: "Recovered deleted shadow wallet note", is_recovered: true, confidence: 0.94 },
      { timestamp: "2026-10-16T14:48:00Z", device_type: "WINDOWS", artifact_type: "BROWSER_HISTORY", artifact_id: "art_win_001", content_summary: "Blockchain balance check on ransom wallet", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T14:52:10Z", device_type: "WINDOWS", artifact_type: "EVENT_LOG", artifact_id: "art_win_002", content_summary: "Tor Browser execution with remote proxy", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T15:05:00Z", device_type: "WINDOWS", artifact_type: "NETWORK_EXFIL", artifact_id: "art_win_003", content_summary: "1.84 GB outbound encrypted exfiltration", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T15:08:44Z", device_type: "ALEXA_IOT", artifact_type: "VOICE_TRANSCRIPT", artifact_id: "art_iot_001", content_summary: "Mute microphone and sound masking command", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T15:15:30Z", device_type: "ALEXA_IOT", artifact_type: "DEVICE_PRESENCE", artifact_id: "art_iot_002", content_summary: "Premise vacated via keypad smart lock", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T15:20:00Z", device_type: "ALEXA_IOT", artifact_type: "NETWORK_BEACON", artifact_id: "art_iot_003", content_summary: "Wi-Fi disassociation of suspect mobile device", is_recovered: false, confidence: 1.0 },
      { timestamp: "2026-10-16T15:35:10Z", device_type: "ANDROID", artifact_type: "GEOLOCATION_GPS", artifact_id: "art_and_004", content_summary: "Suspect geolocated en route near highway exit", is_recovered: false, confidence: 1.0 }
    ],
    event_chains: [
      {
        chain_id: "CHAIN-01",
        description: "Ransom demand -> Exfiltration -> Premise abandonment chain",
        artifacts: ["art_and_001", "art_win_001", "art_win_003", "art_iot_001", "art_iot_002"]
      }
    ]
  },
  audit_chain: [
    {
      entry_id: "AUDIT-001",
      timestamp: "2026-10-16T16:00:01Z",
      action: "REPRODUCIBILITY_CONFIGURATION",
      actor: "PipelineRunner",
      input_hash: "a4f102c98d7b6531",
      output_hash: "98e3b2a1c0f45678",
      entry_hash: "3a4b5c6d7e8f90123456789abcdef012",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "3045022100a98f12b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f90123456789abcdef",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-002",
      timestamp: "2026-10-16T16:00:04Z",
      action: "DATA_ACQUISITION",
      actor: "Phase1_Connectors",
      input_hash: "e5d6c7b8a9012345",
      output_hash: "7f8e9d0a1b2c3d4e",
      entry_hash: "5c6d7e8f90123456789abcdef0123456",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "304402207b8c9d0e1f2a3b4c5d6e7f8091a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-003",
      timestamp: "2026-10-16T16:00:08Z",
      action: "SLACK_SPACE_RECOVERY",
      actor: "MLSlackScanner_RF",
      input_hash: "7f8e9d0a1b2c3d4e",
      output_hash: "2b3c4d5e6f7a8b9c",
      entry_hash: "8f90123456789abcdef0123456789abc",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "3045022100f9e8d7c6b5a43210fedcba9876543210abcdef0123456789abcdef",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-004",
      timestamp: "2026-10-16T16:00:15Z",
      action: "FEDERATED_TRIAGE_TRAINING",
      actor: "FlowerServer_FedAvg",
      input_hash: "2b3c4d5e6f7a8b9c",
      output_hash: "4a5b6c7d8e9f0123",
      entry_hash: "123456789abcdef0123456789abcdef0",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "30450221008f4e2b19c83a71b4092d6e3f4a8b7c91e0d2f3a4b5c6d7e8f90123",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-005",
      timestamp: "2026-10-16T16:00:22Z",
      action: "PRIVACY_LEAKAGE_EVALUATION",
      actor: "MembershipInferenceEvaluator",
      input_hash: "4a5b6c7d8e9f0123",
      output_hash: "1a2b3c4d5e6f7a8b",
      entry_hash: "def0123456789abcdef0123456789abc",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "304402202c7d9a1f8e3b4a5c6d7e8f90123456789abcdef0123456789abcdef",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-006",
      timestamp: "2026-10-16T16:00:30Z",
      action: "CROSS_DEVICE_CORRELATION",
      actor: "CrossDeviceLinker_FAISS",
      input_hash: "1a2b3c4d5e6f7a8b",
      output_hash: "9f8e7d6c5b4a3210",
      entry_hash: "789abcdef0123456789abcdef0123456",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "3045022100a1b2c3d4e5f60718293a4b5c6d7e8f90123456789abcdef0123456",
      signing_key_ephemeral: false
    },
    {
      entry_id: "AUDIT-007",
      timestamp: "2026-10-16T16:00:35Z",
      action: "EXPLANATION_FAITHFULNESS_VALIDATION",
      actor: "ExplanationValidator",
      input_hash: "9f8e7d6c5b4a3210",
      output_hash: "8e7d6c5b4a3210fe",
      entry_hash: "cdef0123456789abcdef0123456789ab",
      signing_key_fingerprint: "ed25519:7b3a9c",
      signature: "30450221003d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8091a2b3c4d5e6f7a8b9c0d1",
      signing_key_ephemeral: false
    }
  ],
  is_valid_chain: true,
  faithfulness_results: {
    overall_faithfulness_score: 0.774,
    mean_evidence_precision: 0.960,
    mean_evidence_recall: 0.960,
    mean_comprehensiveness: 0.812,
    mean_sufficiency_gap: 0.048,
    total_validated_cases: 30,
    attribution_method: "Deterministic 32-Permutation SHAP"
  },
  privacy_evaluation: {
    roc_auc: 0.532,
    max_attack_advantage: 0.100,
    accuracy_at_threshold_0_5: 0.540,
    interpretation: "Attacker advantage is near random guessing baseline (0.50). Low empirical membership privacy leakage detected across federated rounds."
  },
  graph: {
    nodes: [
      { id: "dev_android", label: "Pixel 7 Pro", type: "device", details: { os: "Android 14", owner: "Suspect Target" } },
      { id: "dev_windows", label: "Workstation PC", type: "device", details: { os: "Windows 11 Pro", ip: "198.51.100.42" } },
      { id: "dev_alexa", label: "Echo Dot IoT", type: "device", details: { os: "FireOS", room: "Office" } },
      
      { id: "ent_btc", label: "1A1zP1eP5QGe... (BTC)", type: "entity", details: { category: "BTC_WALLET", balance: "4.82 BTC" } },
      { id: "ent_phone", label: "+1-555-019-2834", type: "entity", details: { category: "PHONE_NUMBER", provider: "Burner eSIM" } },
      { id: "ent_ip", label: "198.51.100.42 (Proxy)", type: "entity", details: { category: "IP_ADDRESS", asn: "Tor Exit Relay" } },
      { id: "ent_exfil", label: "203.0.113.88 (Target)", type: "entity", details: { category: "IP_ADDRESS", location: "Offshore Cloud" } },
      
      { id: "art_sms", label: "SMS: Ransom Demand", type: "artifact", details: { type: "SMS", recovered: false } },
      { id: "art_slack", label: "Slack Space Carved Note", type: "artifact", details: { type: "RECOVERED_SQLITE", recovered: true, confidence: "94%" } },
      { id: "art_tor", label: "Tor Execution Event 4688", type: "artifact", details: { type: "EVENT_LOG", recovered: false } },
      { id: "art_tunnel", label: "1.84 GB Outbound Tunnel", type: "artifact", details: { type: "NETWORK_EXFIL", recovered: false } },
      { id: "art_voice", label: "Mute Mic Alexa Voice", type: "artifact", details: { type: "VOICE", recovered: false } }
    ],
    links: [
      { source: "dev_android", target: "art_sms", relation: "EXTRACTED_FROM", weight: 0.9 },
      { source: "dev_android", target: "art_slack", relation: "CARVED_FROM", weight: 0.95 },
      { source: "dev_windows", target: "art_tor", relation: "LOGGED_BY", weight: 0.85 },
      { source: "dev_windows", target: "art_tunnel", relation: "EXFILTRATED_FROM", weight: 0.9 },
      { source: "dev_alexa", target: "art_voice", relation: "RECORDED_BY", weight: 0.8 },
      
      { source: "art_sms", target: "ent_btc", relation: "DEMANDS_PAYMENT_TO", weight: 1.0 },
      { source: "art_sms", target: "ent_phone", relation: "SENT_FROM", weight: 0.95 },
      { source: "art_slack", target: "ent_btc", relation: "SHADOW_TRANSACTION", weight: 0.88 },
      { source: "art_tor", target: "ent_ip", relation: "ROUTED_THROUGH", weight: 0.92 },
      { source: "art_tunnel", target: "ent_exfil", relation: "UPLOADED_TO", weight: 0.95 },
      
      { source: "art_sms", target: "art_tor", relation: "CROSS_DEVICE_CORRELATION", weight: 0.84, similarity: 0.84 },
      { source: "art_slack", target: "art_tunnel", relation: "TIMELINE_CHAIN", weight: 0.79, similarity: 0.79 },
      { source: "art_voice", target: "art_tunnel", relation: "TEMPORAL_PROXIMITY", weight: 0.72, similarity: 0.72 }
    ]
  }
};
